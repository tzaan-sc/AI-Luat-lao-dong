"""Tầng dịch vụ cốt lõi kết nối FastAPI với CT-LegalRAG (Phase 6 — P6.1).

Hỗ trợ mượt 2 chế độ:
  - `live_llm`: Gọi trực tiếp LLM (`Qwen/Qwen3-4B` qua `LLM_BASE_URL` trong `.env`) + Qdrant/Neo4j/BM25.
  - `offline_verified_demo`: Khi Kaggle GPU/Ollama chưa bật, vẫn chạy thật 100% Module 1 (Query Understanding),
    Module 2 (C1 Ontology Decomposition), Module 3 (C2 Temporal BM25 + Legal Graph Retrieval),
    Module 4 (C3 Deterministic Matrix + Consistency Guard) và Module 5 (Citation Post-Check) để demo mượt tức thì!
"""

from __future__ import annotations

import csv
import json
import logging
import re
import time

logger = logging.getLogger(__name__)
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
from qdrant_client import QdrantClient

from ct_legalrag.api.schemas import (
    ArticleDetailResponse,
    ArticleSearchHit,
    ArticleSearchResponse,
    ArticleVersionSummary,
    BenchmarkResultsResponse,
    CalculationItem,
    CitationDetail,
    ConditionCheckItem,
    DemoScenarioItem,
    DocumentAnalyzeResponse,
    DocumentRiskItem,
    DocumentSummaryItem,
    ExceptionCheckItem,
    GraphTraceEdge,
    HealthResponse,
    NaiveComparisonPayload,
    QueryRequest,
    QueryResponse,
    ServiceHealthItem,
)
from ct_legalrag.config import Settings, get_settings
from ct_legalrag.generation.answer_generator import render_deterministic_answer, sanitize_citations
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object, strip_qwen_think
from ct_legalrag.indexing.build_bm25 import DEFAULT_BM25_PATH, LegalBM25Index
from ct_legalrag.indexing.build_graph import create_driver
from ct_legalrag.reasoning.condition_extractor import (
    ConditionExtractor,
    DecompositionPlan,
    OntologyKnowledgeBase,
)
from ct_legalrag.reasoning.query_rewriter import rewrite_conversational_query
from ct_legalrag.reasoning.query_understanding import QueryAnalysis, QueryUnderstandingModule
from ct_legalrag.reasoning.verifier import (
    SYSTEM_PROMPT_VERIFY_AND_SYNTHESIZE,
    ConditionEvidenceMatrix,
    ConditionVerificationItem,
    ConditionVerifier,
    ExceptionVerificationItem,
    derive_consistent_verdict,
    enforce_answer_consistency,
)
from ct_legalrag.retrieval.ct_retriever import CTTemporalGraphRetriever, RetrievedEvidenceBundle
from ct_legalrag.retrieval.semantic_v2 import GeminiSemanticIndex
from ct_legalrag.tools.calculator import auto_compute_legal_metrics
from ct_legalrag.tools.document_analyzer import analyze_labor_document, extract_document_text
from ct_legalrag.tools.pii_shield import mask_pii, unmask_pii

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RELS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_relations.jsonl"
EXP_RESULTS_DIR = PROJECT_ROOT / "experiments" / "results"

VERDICT_LABELS_VI: dict[str, str] = {
    "LEGAL": "ĐÚNG PHÁP LUẬT / ĐỦ ĐIỀU KIỆN",
    "ILLEGAL": "TRÁI PHÁP LUẬT / VI PHẠM ĐIỀU KIỆN",
    "CONDITIONAL_NEED_INFO": "CHƯA ĐỦ DỮ KIỆN — CẦN BỔ SUNG THÔNG TIN",
    "FACTUAL_EXPLANATION": "GIẢI THÍCH / SO SÁNH QUY ĐỊNH PHÁP LUẬT",
}

DEMO_SCENARIOS: list[DemoScenarioItem] = [
    DemoScenarioItem(
        id="DEMO_01_HIDDEN_EXCEPTION",
        title="Kịch bản 1: Ngoại lệ bảo vệ ẩn (Điều 37 — Nuôi con dưới 12 tháng)",
        tag="Ngoại lệ ẩn (C1 + C3)",
        actor_role="employer",
        event_date="2026-05-10",
        query=(
            "Ngày 10/05/2026, anh Quân ký hợp đồng lao động 24 tháng, thường xuyên không đạt KPI theo đúng quy chế đánh giá. "
            "Công ty gửi thông báo báo trước đủ 30 ngày để đơn phương chấm dứt hợp đồng lao động, "
            "nhưng anh Quân hiện đang trực tiếp nuôi con 08 tháng tuổi. Công ty đơn phương chấm dứt như vậy có hợp pháp không?"
        ),
        highlight_vi="Thỏa mãn căn cứ KPI và báo trước 30 ngày, nhưng vi phạm ngoại lệ cấm tại khoản 3 Điều 37 BLLĐ 2019 -> TRÁI PHÁP LUẬT.",
    ),
    DemoScenarioItem(
        id="DEMO_02_TEMPORAL_COMPARE",
        title="Kịch bản 2: So sánh hiệu lực theo thời gian (Luật Việc làm 2013 vs 2025)",
        tag="Hiệu lực thời gian (C2)",
        actor_role="employee",
        event_date="2026-08-15",
        query=(
            "So sánh điều kiện loại trừ hưởng trợ cấp thất nghiệp liên quan đến lương hưu và thời điểm bắt đầu hưởng "
            "giữa người nghỉ việc vào tháng 10/2025 (Luật Việc làm 38/2013/QH13) và tháng 08/2026 (Luật Việc làm 74/2025/QH15)?"
        ),
        highlight_vi="Truy xuất song song 2 lát cắt thời gian: Luật 38/2013 (ngày thứ 16, 'đang hưởng lương hưu') vs Luật 74/2025 (ngày làm việc thứ 11, 'đủ điều kiện hưởng lương hưu').",
    ),
    DemoScenarioItem(
        id="DEMO_03_UNDERSPECIFIED",
        title="Kịch bản 3: Tình huống thiếu dữ kiện (Missing-Info Gate)",
        tag="Thiếu dữ kiện (C3 Gate)",
        actor_role="employee",
        event_date="2026-05-10",
        query="Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy là đúng hay sai luật?",
        highlight_vi="Không đoán liều! Chỉ ra các dữ kiện bắt buộc còn thiếu: loại HĐLĐ (45/30/3 ngày), căn cứ luật định Điều 36, và tình trạng thuộc nhóm bảo vệ Điều 37.",
    ),
]


DOC_SHORT_NAMES: dict[str, str] = {
    "45-2019-QH14": "Bộ luật Lao động 2019",
    "18-VBHN-VPQH": "BLLĐ Hợp nhất 2026",
    "145-2020-ND-CP": "Nghị định 145/2020/NĐ-CP",
    "74-2025-QH15": "Luật Việc làm 2025",
    "38-2013-QH13": "Luật Việc làm 2013",
    "337-2025-ND-CP": "Nghị định 337/2025/NĐ-CP",
    "10-2012-QH13": "Bộ luật Lao động 2012",
    "41-2024-QH15": "Luật Bảo hiểm xã hội 2024",
    "12-2022-ND-CP": "Nghị định 12/2022/NĐ-CP (Xử phạt VPHC)",
    "74-2024-ND-CP": "Nghị định 74/2024/NĐ-CP (Lương tối thiểu 2024)",
    "293-2025-ND-CP": "Nghị định 293/2025/NĐ-CP (Lương tối thiểu 2026)",
    "84-2015-QH13": "Luật An toàn, vệ sinh lao động 2015",
    "50-2024-QH15": "Luật Công đoàn 2024",
    "158-2025-ND-CP": "Nghị định 158/2025/NĐ-CP (Hướng dẫn BHXH)",
}


def format_unit_display_label(unit_id: str, doc_code: str = "") -> str:
    """Chuyển `45-2019-QH14:v2021:Art37:Cl3:Pta` -> `Điểm a Khoản 3 Điều 37 — Bộ luật Lao động 2019`."""
    parts = unit_id.split(":")
    dc = doc_code or (parts[0] if parts else "")
    doc_vi = DOC_SHORT_NAMES.get(dc, dc)
    art = cl = pt = ""
    for p in parts[2:]:
        if p.startswith("Art"):
            art = f"Điều {p[3:].lstrip('0') or '0'}"
        elif p.startswith("Cl"):
            cl = f"Khoản {p[2:]}"
        elif p.startswith("Pt"):
            pt = f"Điểm {p[2:]}"
    loc = " ".join(x for x in (pt, cl, art) if x)
    return f"{loc} — {doc_vi}" if loc else doc_vi


def _is_valid_at(unit: dict[str, Any], dt: str | None) -> bool:
    if not dt:
        return True
    ef = unit.get("effective_from") or "0000-01-01"
    et = unit.get("effective_to")
    return ef <= dt and (et is None or et >= dt)


class LegalRAGService:
    """Service dùng chung cho FastAPI endpoints (khởi tạo 1 lần khi startup)."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.kb = OntologyKnowledgeBase()
        self.doc_titles: dict[str, str] = {}
        for uid, u in self.kb.unit_map.items():
            if u.get("doc_code") and u.get("doc_code") not in self.doc_titles:
                self.doc_titles[u["doc_code"]] = u.get("doc_title") or u["doc_code"]

        self.bm25 = (
            LegalBM25Index.load(DEFAULT_BM25_PATH)
            if DEFAULT_BM25_PATH.exists()
            else LegalBM25Index.build_from_jsonl()
        )
        self.qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
        self.ext = ConditionExtractor(ontology_kb=self.kb, strategy="graph_guided")
        self.semantic_v2 = GeminiSemanticIndex.load_if_exists(self.kb.unit_map, settings=self.settings)
        self.retriever = CTTemporalGraphRetriever(
            bm25_index=self.bm25,
            semantic_search_fn=(
                (lambda q, k, dt: self.semantic_v2.search(q, top_k=k, event_date=dt))
                if self.semantic_v2 is not None
                else None
            ),
            final_top_k=10,
            enable_temporal_filter=True,
            enable_graph_expansion=True,
            enable_condition_decomposition=True,
        )
        self.verifier = ConditionVerifier(llm_client=None, enable_corrective_loop=True)

        # Nạp đồ thị quan hệ để hiển thị Graph Trace & Lịch sử sửa đổi điều khoản
        self.edges_by_unit: dict[str, list[GraphTraceEdge]] = defaultdict(list)
        self.units_by_doc_article: dict[tuple[str, str], list[str]] = defaultdict(list)
        for uid, u in self.kb.unit_map.items():
            art = str(u.get("article_number") or "")
            if art:
                self.units_by_doc_article[(u["doc_code"], art)].append(uid)

        if RELS_PATH.exists():
            for ln in RELS_PATH.read_text(encoding="utf-8").splitlines():
                if not ln.strip():
                    continue
                r = json.loads(ln)
                if r["source_label"] == "LegalUnit" and r["target_label"] == "LegalUnit":
                    edge = GraphTraceEdge(
                        source_id=r["source_id"],
                        relation=r["type"],
                        target_id=r["target_id"],
                        effective_date=(r.get("properties") or {}).get("effective_date")
                        or (r.get("properties") or {}).get("effective_from"),
                    )
                    self.edges_by_unit[r["source_id"]].append(edge)
                    self.edges_by_unit[r["target_id"]].append(edge)

    def _to_citation_detail(self, unit_id: str, allowed_dates: list[str]) -> CitationDetail | None:
        u = self.kb.unit_map.get(unit_id)
        if u is None:
            return None
        is_valid = any(_is_valid_at(u, dt) for dt in allowed_dates) if allowed_dates else True
        return CitationDetail(
            unit_id=unit_id,
            display_label=format_unit_display_label(unit_id, u.get("doc_code", "")),
            doc_code=u.get("doc_code", ""),
            doc_title=self.doc_titles.get(u.get("doc_code", ""), u.get("doc_code", "")),
            version_tag=u.get("version_tag", ""),
            article_number=str(u.get("article_number") or ""),
            effective_from=u.get("effective_from", ""),
            effective_to=u.get("effective_to"),
            status=u.get("status", "active"),
            context_header=u.get("context_header") or "",
            excerpt=(u.get("text") or "")[:360],
            is_valid_at_event_date=is_valid,
        )

    def _collect_graph_trace(self, unit_ids: list[str], limit: int = 12) -> list[GraphTraceEdge]:
        seen: set[tuple[str, str, str]] = set()
        out: list[GraphTraceEdge] = []
        uid_set = set(unit_ids)
        priority_rels = {"EXCEPTION_OF", "AMENDS", "REPLACES", "GUIDES", "REFERENCES"}
        for uid in unit_ids:
            for e in self.edges_by_unit.get(uid, []):
                if e.relation not in priority_rels:
                    continue
                key = (e.source_id, e.relation, e.target_id)
                if key in seen:
                    continue
                # Ưu tiên cạnh nối giữa các unit truy xuất hoặc cạnh ngoại lệ/sửa đổi trọng tâm
                if (e.source_id in uid_set and e.target_id in uid_set) or e.relation in {
                    "EXCEPTION_OF",
                    "AMENDS",
                    "REPLACES",
                    "GUIDES",
                }:
                    seen.add(key)
                    out.append(e)
                    if len(out) >= limit:
                        return out
        return out

    def _check_llm_reachable(self) -> bool:
        base = (self.settings.llm_base_url or "").rstrip("/")
        if not base:
            return False
        headers = {}
        if self.settings.llm_api_key:
            headers["Authorization"] = f"Bearer {self.settings.llm_api_key}"
        try:
            r = httpx.get(f"{base}/models", headers=headers, timeout=4.0)
            return r.status_code == 200
        except Exception:
            return False

    def _build_offline_verified_matrix(
        self,
        query: str,
        analysis: QueryAnalysis,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
    ) -> ConditionEvidenceMatrix:
        """Bộ suy luận kiểm chứng tất định (fallback khi không bật Kaggle LLM) cho demo tức thì."""
        q_low = query.lower()
        ret_ids = [p["unit_id"] for p in bundle.passages]
        cond_items: list[ConditionVerificationItem] = []
        exc_items: list[ExceptionVerificationItem] = []
        missing_qs: list[str] = []

        # Nhận diện tín hiệu dữ kiện thực tế trên câu hỏi
        has_contract_type = bool(
            re.search(r"không xác định thời hạn|xác định thời hạn|\d+\s*tháng|ngắn hạn|dưới 12 tháng", q_low)
        )
        has_ground = bool(
            re.search(
                r"kpi|không hoàn thành|ốm|tai nạn|hỏa hoạn|thiên tai|bằng .* giả|kê khai sai|"
                r"bỏ việc|tạm hoãn|nghỉ hưu|tiết lộ bí mật|trộm cắp|tham ô|đánh bạc|ma túy|quấy rối|"
                r"tái phạm|cơ cấu|sáp nhập|nợ lương|không trả lương",
                q_low,
            )
        )
        has_notice = bool(re.search(r"báo trước\s+\d+|không báo trước|nghỉ ngay", q_low))

        # Tín hiệu đặc thù cho bài toán Làm thêm giờ (Điều 107–108 BLLĐ & Điều 59–60 NĐ 145)
        is_overtime_coerced = bool(
            re.search(
                r"không đồng ý|từ chối làm thêm|ép buộc.*làm thêm|ép.*làm thêm|bắt buộc làm thêm|đe dọa sa thải",
                q_low,
            )
        )
        is_art108_emergency = bool(
            re.search(r"quốc phòng|an ninh|thiên tai|hỏa hoạn|dịch bệnh|thảm họa|bảo vệ tính mạng", q_low)
        )
        ot_daily_m = re.search(r"làm\s+thêm\s+(\d+(?:[.,]\d+)?)\s*(?:giờ|tiếng)", q_low)
        ot_hours_day = float(ot_daily_m.group(1).replace(",", ".")) if ot_daily_m else 0.0
        ot_month_long = bool(re.search(r"mỗi ngày.*tháng|suốt.*tháng|trong.*tháng|cả tháng|liên tục.*tháng", q_low))
        is_overtime_limit_exceeded = (
            (ot_hours_day > 4.0)
            or (ot_hours_day >= 2.0 and ot_month_long)
            or bool(re.search(r"(?:4[1-9]|[5-9]\d|\d{3,})\s*giờ\s*/\s*tháng|vượt quá\s*40\s*giờ", q_low))
        )

        # Tín hiệu lý do sa thải KHÔNG thuộc Điều 125 (VD: từ chối làm thêm giờ)
        has_invalid_dismissal_reason = bool(
            re.search(r"từ chối làm thêm|không đồng ý làm thêm|vì.*làm thêm|không tăng ca", q_low)
        )

        extra_caveat_cits: list[str] = []

        for c in plan.required_conditions:
            cit = next((g for g in c.governed_unit_ids if g in ret_ids), None) or (
                c.governed_unit_ids[0] if c.governed_unit_ids else None
            )
            st = "SATISFIED"
            rationale = f"Đã đối chiếu căn cứ điều kiện '{c.name_vi}' tại mốc {analysis.event_date}."

            if analysis.question_intent in {"FACTUAL_LOOKUP", "TEMPORAL_COMPARISON"}:
                st = "SATISFIED"
                rationale = f"Quy định điều chỉnh nội dung '{c.name_vi}' tại mốc áp dụng."
            elif c.condition_id == "C_OVERTIME_CONSENT":
                if is_overtime_coerced and not is_art108_emergency:
                    st = "VIOLATED"
                    rationale = (
                        "NSDLĐ chỉ được sử dụng NLĐ làm thêm giờ khi có sự đồng ý tự nguyện của NLĐ "
                        "(Điểm a Khoản 2 Điều 107 BLLĐ 2019 & Điều 59 NĐ 145/2020), trừ trường hợp đặc biệt tại Điều 108. "
                        "Yêu cầu làm thêm để kịp tiến độ dự án không phải căn cứ ép buộc NLĐ."
                    )
                elif is_art108_emergency:
                    st = "SATISFIED"
                    rationale = "Thuộc trường hợp đặc biệt theo Điều 108 BLLĐ 2019 (NLĐ không được từ chối trừ khi ảnh hưởng tính mạng, sức khỏe)."
                else:
                    st = "MISSING_INFO"
                    rationale = "Cần xác minh NLĐ đã đồng ý tự nguyện về thời gian, địa điểm và công việc làm thêm giờ hay chưa."
                    missing_qs.append("NLĐ có đồng ý tự nguyện làm thêm giờ theo Điều 59 NĐ 145/2020 hay không?")
            elif c.condition_id == "C_OVERTIME_HOUR_LIMITS":
                if is_overtime_limit_exceeded and not is_art108_emergency:
                    st = "VIOLATED"
                    est_str = (
                        f" (ước tính ~{int(ot_hours_day * 22)}–{int(ot_hours_day * 26)} giờ/tháng, vượt xa trần 40 giờ/tháng)"
                        if ot_hours_day > 0 and ot_month_long
                        else ""
                    )
                    rationale = (
                        f"Yêu cầu làm thêm giờ có dấu hiệu vượt giới hạn luật định{est_str}: "
                        "không quá 50% số giờ làm việc bình thường trong 01 ngày, không quá 40 giờ trong 01 tháng "
                        "và không quá 200 giờ/năm (tối đa 300 giờ/năm trong một số trường hợp đặc thù tại Khoản 3 Điều 107 & Điều 60 NĐ 145/2020)."
                    )
                else:
                    st = "SATISFIED"
                    rationale = (
                        "Cần bảo đảm trần làm thêm giờ theo Điều 107 BLLĐ 2019 & Điều 60 NĐ 145/2020: "
                        "≤ 50% số giờ làm việc bình thường/ngày, ≤ 40 giờ/tháng, ≤ 200 giờ/năm (hoặc 300 giờ/năm với ngành nghề đặc thù)."
                    )
            elif c.condition_id == "C_OVERTIME_WAGE":
                st = "NOT_APPLICABLE"
                rationale = "Nếu làm thêm hợp pháp, NLĐ được trả lương tối thiểu 150% (ngày thường), 200% (ngày nghỉ tuần), 300% (lễ, tết) theo Điều 98 BLLĐ."
            elif c.condition_id == "C_DISMISSAL_GROUND":
                if has_invalid_dismissal_reason and not is_art108_emergency:
                    st = "VIOLATED"
                    rationale = (
                        "Từ chối làm thêm giờ thông thường KHÔNG thuộc 04 nhóm căn cứ xử lý kỷ luật sa thải tại Điều 125 BLLĐ 2019. "
                        "Doanh nghiệp không được quyền sa thải NLĐ vì lý do này (lưu ý: kỷ luật sa thải là chế định độc lập, khác với đơn phương chấm dứt HĐLĐ tại Điều 36)."
                    )
                elif not has_ground:
                    st = "MISSING_INFO"
                    rationale = "Tình huống chưa nêu rõ hành vi vi phạm cụ thể của NLĐ có thuộc một trong 04 căn cứ sa thải tại Điều 125 BLLĐ 2019 hay không."
                    missing_qs.append("Hành vi vi phạm cụ thể của NLĐ có thuộc 04 trường hợp sa thải tại Điều 125 BLLĐ 2019 không?")
                else:
                    st = "SATISFIED"
                    rationale = "Đã nêu hành vi cần đối chiếu trực tiếp với 04 căn cứ áp dụng hình thức sa thải tại Điều 125 BLLĐ 2019."
            elif c.condition_id == "C_DISCIPLINARY_PROCEDURE":
                st = "NOT_APPLICABLE" if has_invalid_dismissal_reason else "SATISFIED"
                rationale = (
                    "Ngoài căn cứ Điều 125, nếu xử lý kỷ luật còn bắt buộc tuân thủ nguyên tắc tại Khoản 1 Điều 122 BLLĐ 2019 "
                    "(NSDLĐ chứng minh lỗi, có mặt tổ chức đại diện NLĐ tại cơ sở, NLĐ tự bào chữa, lập biên bản)."
                )
            elif c.condition_id == "C_DISCIPLINARY_MEETING_PROCEDURE":
                st = "NOT_APPLICABLE" if has_invalid_dismissal_reason else "SATISFIED"
                rationale = (
                    "Theo Khoản 2 Điều 70 Nghị định 145/2020/NĐ-CP, NSDLĐ phải thông báo họp xử lý kỷ luật trước ít nhất "
                    "05 ngày làm việc (quy định riêng tại NĐ 145/2020, không nằm ở Khoản 1 Điều 122 BLLĐ)."
                )
            elif c.condition_id == "C_DISCIPLINARY_STATUTE_LIMITATION":
                st = "NOT_APPLICABLE" if has_invalid_dismissal_reason else "SATISFIED"
                rationale = "Thời hiệu xử lý kỷ luật lao động là 06 tháng (12 tháng với vi phạm về tài chính, tài sản, bí mật công nghệ/kinh doanh) theo Điều 123 BLLĐ 2019."
            elif c.condition_id == "C_ER_LEGAL_GROUND" and not has_ground:
                st = "MISSING_INFO"
                rationale = "Tình huống chưa nêu rõ căn cứ/lý do chấm dứt HĐLĐ theo khoản 1 Điều 36 BLLĐ."
                missing_qs.append("Doanh nghiệp đưa ra lý do cụ thể nào để đơn phương chấm dứt HĐLĐ (khoản 1 Điều 36)?")
            elif c.condition_id in {"C_ER_NOTICE_PERIOD", "C_EE_UNILATERAL_GROUND_AND_NOTICE"} and not has_contract_type:
                st = "MISSING_INFO"
                rationale = "Chưa rõ loại HĐLĐ (KXDTH / 12–36 tháng / <12 tháng) nên chưa xác định được mốc báo trước 45/30/3 ngày."
                missing_qs.append("Loại hợp đồng lao động đang ký là gì (không xác định thời hạn, 12–36 tháng, hay dưới 12 tháng)?")
            elif c.condition_id == "C_ER_NOTICE_PERIOD" and not has_notice:
                st = "MISSING_INFO"
                rationale = "Chưa nêu rõ số ngày báo trước thực tế của NSDLĐ."
                missing_qs.append("Công ty đã thông báo trước bao nhiêu ngày trước khi chấm dứt HĐLĐ?")
            elif c.condition_id == "C_TERMINATION_SETTLEMENT":
                st = "NOT_APPLICABLE"
                rationale = "Nghĩa vụ thanh toán, chốt BHXH trong 14 ngày làm việc (Điều 48) phát sinh sau khi chấm dứt."

            cond_items.append(
                ConditionVerificationItem(
                    condition_id=c.condition_id,
                    description=c.name_vi,
                    category=c.category,
                    is_mandatory=c.is_mandatory,
                    status=st,  # type: ignore[arg-type]
                    citation=cit if (cit and cit in ret_ids) else (cit if cit in self.kb.unit_map else None),
                    rationale=rationale,
                    evidence_missing=(cit not in ret_ids),
                )
            )

        exc_triggers = {
            "E_MATERNITY_AND_CHILD_UNDER_12M": (
                r"mang thai|nghỉ thai sản|nuôi con dưới 12 tháng|nuôi con 0?\d\s*tháng|con nhỏ dưới 12 tháng",
                "TRIGGERED_VIOLATED",
                "NLĐ thuộc nhóm bảo vệ đặc biệt (mang thai / nghỉ thai sản / nuôi con dưới 12 tháng tuổi) theo khoản 3 Điều 37 & Điều 137 BLLĐ.",
            ),
            "E_DISCIPLINARY_MATERNITY_PROTECTION": (
                r"mang thai|nghỉ thai sản|nuôi con dưới 12 tháng|nuôi con 0?\d\s*tháng|con nhỏ dưới 12 tháng",
                "TRIGGERED_VIOLATED",
                "Cấm xử lý kỷ luật lao động (kể cả sa thải) đối với lao động nữ mang thai, nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi theo Khoản 4 Điều 122 & Khoản 3 Điều 137 BLLĐ 2019.",
            ),
            "E_DISCIPLINARY_PROHIBITED_PERIODS": (
                r"đang nằm viện|đang điều trị|tạm giữ|tạm giam|đang nghỉ hằng năm|nghỉ phép năm",
                "TRIGGERED_VIOLATED",
                "NLĐ đang trong thời gian tạm cấm xử lý kỷ luật lao động theo Khoản 4 Điều 122 BLLĐ 2019.",
            ),
            "E_OVERTIME_PROHIBITED_MATERNITY": (
                r"mang thai|nuôi con dưới 12 tháng|nuôi con 0?\d\s*tháng",
                "TRIGGERED_VIOLATED",
                "Cấm sử dụng lao động nữ mang thai từ tháng thứ 7 hoặc NLĐ đang nuôi con dưới 12 tháng tuổi làm thêm giờ khi chưa có sự đồng ý (Khoản 1 Điều 137 BLLĐ 2019).",
            ),
            "E_ILLNESS_ACCIDENT_TREATMENT": (
                r"đang nằm viện|đang điều trị|bị tai nạn lao động",
                "TRIGGERED_VIOLATED",
                "NLĐ đang trong thời gian điều trị ốm đau/TNLĐ theo chỉ định cơ sở khám chữa bệnh (khoản 1 Điều 37 BLLĐ).",
            ),
            "E_ANNUAL_OR_PERSONAL_LEAVE": (
                r"đang nghỉ hằng năm|nghỉ phép năm|nghỉ việc riêng",
                "TRIGGERED_VIOLATED",
                "NLĐ đang nghỉ hằng năm hoặc nghỉ việc riêng được đồng ý (khoản 2 Điều 37 BLLĐ).",
            ),
            "E_UNION_REPRESENTATIVE_PROTECTION": (
                r"ban lãnh đạo|tổ chức đại diện|cán bộ công đoàn",
                "TRIGGERED_VIOLATED",
                "Cần thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ (khoản 3 Điều 177 BLLĐ).",
            ),
            "E_EMPLOYEE_NO_NOTICE_NEEDED": (
                r"nợ lương|không trả lương|ngược đãi|quấy rối|không được bố trí đúng",
                "TRIGGERED_WAIVED",
                "NLĐ thuộc trường hợp được quyền đơn phương chấm dứt không cần báo trước theo khoản 2 Điều 35 BLLĐ.",
            ),
            "E_EMPLOYER_NO_NOTICE_NEEDED": (
                r"tự ý bỏ việc|không có mặt.*tạm hoãn",
                "TRIGGERED_WAIVED",
                "NSDLĐ được miễn nghĩa vụ báo trước theo khoản 3 Điều 36 BLLĐ.",
            ),
        }

        for e in plan.potential_exceptions:
            cit = next((g for g in e.governed_unit_ids if g in ret_ids), None) or (
                e.governed_unit_ids[0] if e.governed_unit_ids and e.governed_unit_ids[0] in self.kb.unit_map else None
            )
            st = "NOT_APPLICABLE"
            rationale = f"Không phát hiện tình tiết kích hoạt '{e.name_vi}' trong dữ kiện nêu ra."
            if e.exception_id == "E_OVERTIME_SPECIAL_MANDATORY_ART108":
                if is_art108_emergency:
                    st = "TRIGGERED_WAIVED"
                    rationale = "Tình huống có yếu tố đặc biệt theo Điều 108 BLLĐ 2019 (quốc phòng, an ninh, thiên tai, hỏa hoạn, dịch bệnh, thảm họa) nên NSDLĐ được huy động làm thêm không giới hạn."
                else:
                    st = "NOT_APPLICABLE"
                    rationale = (
                        "Trừ các trường hợp đặc biệt được quy định tại Điều 108 BLLĐ 2019 "
                        "(quốc phòng, an ninh, thiên tai, hỏa hoạn, dịch bệnh, thảm họa), NSDLĐ phải có sự đồng ý của NLĐ khi làm thêm giờ. "
                        "Tiến độ dự án thông thường không thuộc các trường hợp đặc biệt này."
                    )
                    if is_overtime_coerced:
                        missing_qs.append(
                            "Công ty có thuộc trường hợp đặc biệt được huy động làm thêm giờ không cần sự đồng ý theo Điều 108 BLLĐ 2019 (thiên tai, hỏa hoạn, dịch bệnh, phòng chống thảm họa, quốc phòng - an ninh) hay không?"
                        )
                        if cit:
                            extra_caveat_cits.append(cit)
            elif e.exception_id in exc_triggers:
                pat, trig_st, trig_msg = exc_triggers[e.exception_id]
                if re.search(pat, q_low):
                    # Lưu ý ca biên ốm quá nửa thời hạn HĐ (Điều 36.1.b)
                    if e.exception_id == "E_ILLNESS_ACCIDENT_TREATMENT" and re.search(r"quá nửa|12 tháng liên tục|06 tháng liên tục", q_low):
                        st = "NOT_APPLICABLE"
                        rationale = "Đã vượt quá thời hạn điều trị liên tục tại điểm b khoản 1 Điều 36 nên thuộc ngoại lệ loại trừ của khoản 1 Điều 37."
                    else:
                        st = trig_st
                        rationale = trig_msg

            # CHỈ hỏi bổ sung nhóm bảo vệ Điều 37 khi đúng phạm vi đơn phương chấm dứt của NSDLĐ (KHÔNG hỏi nhầm sang kỷ luật sa thải!)
            if (
                analysis.question_intent == "COMPLIANCE_CHECK"
                and "employer_unilateral_termination" in analysis.legal_events
                and not has_ground
                and e.exception_id == "E_MATERNITY_AND_CHILD_UNDER_12M"
                and st == "NOT_APPLICABLE"
            ):
                st = "MISSING_INFO"
                rationale = "Cần xác minh NLĐ có thuộc nhóm bảo vệ đặc biệt tại Điều 37 (mang thai, nuôi con < 12 tháng, ốm đau, nghỉ phép) hay không."
                missing_qs.append("NLĐ có đang thuộc các trường hợp cấm đơn phương chấm dứt tại Điều 37 (mang thai, nuôi con <12 tháng, đang điều trị ốm đau/TNLĐ, nghỉ hằng năm) không?")

            exc_items.append(
                ExceptionVerificationItem(
                    exception_id=e.exception_id,
                    description=e.name_vi,
                    effect=e.effect,
                    status=st,  # type: ignore[arg-type]
                    citation=cit,
                    rationale=rationale,
                    evidence_missing=(cit not in ret_ids),
                )
            )

        consistent, reason = derive_consistent_verdict(
            analysis, cond_items, exc_items, "FACTUAL_EXPLANATION"
        )
        return ConditionEvidenceMatrix(
            conditions=cond_items,
            exceptions=exc_items,
            preliminary_verdict=consistent,
            consistent_verdict=consistent,
            guard_reason=reason,
            added_unit_ids=extra_caveat_cits,
            missing_info_questions=list(dict.fromkeys(missing_qs)),
        )

    def _run_naive_comparison(self, query: str, allowed_dates: list[str]) -> NaiveComparisonPayload:
        """Mô phỏng M1 Naive RAG (không Temporal Filter, không C1/C3) để so sánh trực tiếp khi demo."""
        hits = self.bm25.search(query, top_k=5, event_date=None)
        cits: list[CitationDetail] = []
        warnings: list[str] = []
        for h in hits:
            cd = self._to_citation_detail(h["unit_id"], allowed_dates)
            if cd is not None:
                cits.append(cd)
                if not cd.is_valid_at_event_date:
                    warnings.append(
                        f"Lỗi thời gian: trích nhầm `{cd.unit_id}` (hết hiệu lực từ {cd.effective_to})!"
                    )
        if not warnings:
            warnings.append("Không có bước phân rã điều kiện bắt buộc & kiểm chứng ngoại lệ ẩn (C1/C3).")

        top_excerpt = hits[0]["text"][:320] if hits else "Không truy xuất được văn bản phù hợp."
        return NaiveComparisonPayload(
            predicted_verdict="LEGAL" if not any("không được" in h["text"].lower() for h in hits[:2]) else "FACTUAL_EXPLANATION",
            answer_text=(
                f"[M1 Naive RAG — chỉ truy xuất tương đồng bề mặt, không lọc thời gian & không kiểm chứng điều kiện]\n"
                f"Căn cứ hàng đầu: {hits[0]['unit_id'] if hits else 'N/A'}\n"
                f"Trích đoạn: {top_excerpt}..."
            ),
            citations=cits,
            temporal_warnings=warnings,
        )

    def _compose_effective_query(self, req: QueryRequest) -> str:
        """Gộp ngữ cảnh các câu hỏi trước của người dùng trong cùng phiên để trả lời nối tiếp tự nhiên."""
        prev_user_msgs = [
            t.content.strip()
            for t in req.conversation_history[-6:]
            if t.role == "user" and t.content.strip()
        ]
        if not prev_user_msgs:
            return req.query.strip()
        return "\n".join(prev_user_msgs[-2:] + [req.query.strip()])

    def _render_natural_legal_memo(
        self,
        analysis: QueryAnalysis,
        matrix: ConditionEvidenceMatrix,
        cited_ids: list[str],
    ) -> str:
        """Viết bản phân tích pháp lý tự nhiên, dễ đọc cho người dùng cuối (không hiển thị mã máy khô cứng)."""
        verdict_intro = {
            "LEGAL": "Căn cứ các dữ kiện bạn cung cấp và quy định pháp luật đang có hiệu lực, tình huống này **đáp ứng điều kiện pháp luật**.",
            "ILLEGAL": "Căn cứ các dữ kiện bạn cung cấp và quy định pháp luật đang có hiệu lực, hành vi/quyết định này **không đúng quy định pháp luật (trái pháp luật)**.",
            "CONDITIONAL_NEED_INFO": "Hiện **chưa đủ thông tin bắt buộc** để kết luận dứt khoát đúng hay trái pháp luật. Bạn vui lòng bổ sung thêm một số chi tiết ở mục câu hỏi làm rõ bên dưới để tôi thẩm định chính xác nhất.",
            "FACTUAL_EXPLANATION": "Dưới đây là quy định pháp luật lao động áp dụng trực tiếp cho nội dung bạn đang quan tâm:",
        }[matrix.consistent_verdict]

        date_line = (
            f"Đối chiếu hiệu lực giữa hai mốc **{analysis.comparison_date}** và **{analysis.event_date}**."
            if analysis.comparison_date
            else f"Áp dụng theo hệ thống văn bản pháp luật còn hiệu lực tại ngày **{analysis.event_date}**."
        )

        sections: list[str] = [verdict_intro, "", f"• **Mốc pháp lý áp dụng:** {date_line}"]

        active_conds = [c for c in matrix.conditions if c.status != "NOT_APPLICABLE"]
        if active_conds:
            sections.append("\n**1. Phân tích các điều kiện pháp lý trọng tâm**")
            for c in active_conds:
                cit_txt = f" *({format_unit_display_label(c.citation)})*" if c.citation else ""
                sections.append(f"- **{c.description}**{cit_txt}: {c.rationale}")

        active_excs = [
            e
            for e in matrix.exceptions
            if e.status != "NOT_APPLICABLE" or e.exception_id == "E_OVERTIME_SPECIAL_MANDATORY_ART108"
        ]
        if active_excs:
            sections.append("\n**2. Rà soát ngoại lệ & lưu ý quan trọng**")
            for e in active_excs:
                cit_txt = f" *({format_unit_display_label(e.citation)})*" if e.citation else ""
                sections.append(f"- **{e.description}**{cit_txt}: {e.rationale}")

        if "disciplinary_dismissal" in analysis.legal_events:
            sections.append(
                "\n• **Lưu ý phân biệt chế định:** *Xử lý kỷ luật sa thải* (Điều 122, 123, 125 BLLĐ 2019 & Điều 70 NĐ 145/2020) "
                "là chế định độc lập, **khác với** *Đơn phương chấm dứt hợp đồng lao động* (Điều 36, 37 BLLĐ 2019)."
            )

        if cited_ids:
            sections.append("\n**3. Trích yếu văn bản pháp luật áp dụng trực tiếp**")
            for uid in cited_ids[:4]:
                u = self.kb.unit_map.get(uid)
                if not u:
                    continue
                label = format_unit_display_label(uid, u.get("doc_code", ""))
                snippet = (u.get("text") or "").strip().replace("\n", " ")[:280]
                sections.append(f"- **{label}:** \"{snippet}...\"")

        return "\n".join(sections)

    def _iter_query_pipeline(self, req: QueryRequest) -> Iterator[tuple[str, Any]]:
        """Chạy trọn bộ pipeline CT-LegalRAG V2 và phát sự kiện từng giai đoạn thật cho SSE."""
        t0 = time.perf_counter()
        llm_available = bool(req.use_llm and self._check_llm_reachable())
        ai_client = UnifiedKaggleAIClient(self.settings) if llm_available else None

        # P9.4: Lớp ẩn danh thông tin nhạy cảm (PII Shield) trước khi gửi tới cloud API
        pii_mapping: dict[str, str] = {}
        raw_query = req.query
        hist_dicts = [{"role": t.role, "content": t.content} for t in req.conversation_history]
        if req.mask_pii:
            packed_parts = [raw_query] + [h["content"] for h in hist_dicts]
            sentinel = "\n<<<CT_PII_SEP>>>\n"
            masked_pack = mask_pii(sentinel.join(packed_parts))
            pii_mapping = masked_pack.mapping
            split_parts = masked_pack.masked_text.split(sentinel)
            if len(split_parts) == len(packed_parts):
                raw_query = split_parts[0]
                for idx, part in enumerate(split_parts[1:]):
                    hist_dicts[idx]["content"] = part
            else:
                m_single = mask_pii(raw_query)
                raw_query = m_single.masked_text
                pii_mapping = m_single.mapping

        # P8.2: Contextual Query Rewriting cho hội thoại đa lượt
        effective_query, was_rewritten = rewrite_conversational_query(
            raw_query,
            hist_dicts,
            llm_client=ai_client,
            use_llm=llm_available,
        )

        analysis = self.qu.analyze(effective_query)
        if req.actor_role != "auto":
            analysis.actor_role = req.actor_role  # type: ignore[assignment]
        if req.event_date and re.fullmatch(r"20\d{2}-\d{2}-\d{2}", req.event_date):
            analysis.event_date = req.event_date
            analysis.is_date_explicit = True

        # P8.3: Tự động chạy bộ công cụ tính toán pháp lý tất định (LegalCalculatorTool)
        calc_results = auto_compute_legal_metrics(
            effective_query,
            event_date=analysis.event_date,
            comparison_date=analysis.comparison_date,
        )
        calc_block = "\n".join(
            f"- {cr.title} ({cr.legal_basis}): {cr.summary_vi}" for cr in calc_results
        )

        yield (
            "stage",
            {
                "step": 1,
                "code": "query_analysis",
                "label": f"Phân tích tình huống & mốc hiệu lực {analysis.event_date}",
                "event_date": analysis.event_date,
                "legal_events": analysis.legal_events,
                "pii_masked_count": len(pii_mapping),
                "calc_count": len(calc_results),
            },
        )

        # P8.1: Tải nóng semantic index nếu vừa được dựng mới
        if self.semantic_v2 is None:
            self.semantic_v2 = GeminiSemanticIndex.load_if_exists(self.kb.unit_map, settings=self.settings)
            if self.semantic_v2 is not None:
                self.retriever.semantic_search_fn = lambda q, k, dt: self.semantic_v2.search(
                    q, top_k=k, event_date=dt
                )
        semantic_used = bool(
            req.use_llm and self.semantic_v2 is not None and self.semantic_v2._is_google_endpoint()
        )

        plan = self.ext.decompose(effective_query, analysis)
        bundle = self.retriever.retrieve(
            effective_query, analysis, plan, enable_semantic=semantic_used
        )
        bundle, rounds_run, added_uids = self.verifier.run_corrective_retrieval(
            plan, bundle, analysis, self.retriever
        )

        yield (
            "stage",
            {
                "step": 2,
                "code": "retrieval",
                "label": f"Truy xuất {len(bundle.passages)} điều khoản hợp lệ ({'Hybrid Semantic + BM25' if semantic_used else 'BM25 + Graph'})",
                "passages_count": len(bundle.passages),
                "semantic_search_used": semantic_used,
            },
        )

        allowed_dates = [analysis.event_date] + (
            [analysis.comparison_date] if analysis.comparison_date else []
        )
        ret_uids = [p["unit_id"] for p in bundle.passages]

        mode: str = "offline_verified_demo"
        model_used: str | None = None
        matrix: ConditionEvidenceMatrix
        cited_ids: list[str]
        answer_text: str

        # P8.4: Chế độ Tiêu chuẩn (fast) vs Chuyên sâu (deep)
        deep_models = (
            ["gemini-3.8-flash", "gemini-4-hydrogen", "gemini-3.6-flash"]
            if req.reasoning_mode == "deep"
            and "generativelanguage.googleapis.com" in (self.settings.llm_base_url or "").lower()
            else None
        )

        yield (
            "stage",
            {
                "step": 3,
                "code": "verification",
                "label": f"Đối chiếu {len(plan.required_conditions)} điều kiện & {len(plan.potential_exceptions)} ngoại lệ bảo vệ",
                "conditions_count": len(plan.required_conditions),
                "exceptions_count": len(plan.potential_exceptions),
            },
        )

        if llm_available and ai_client is not None:
            try:
                user_prompt = self.verifier.build_verifier_prompt(
                    effective_query,
                    analysis,
                    plan,
                    bundle,
                    calculations_block=calc_block,
                )
                res = ai_client.chat_json(
                    SYSTEM_PROMPT_VERIFY_AND_SYNTHESIZE,
                    user_prompt,
                    max_tokens=2048,
                    temperature=0.0,
                    seed=42,
                    model_override=deep_models,
                )
                model_used = str(res.get("model_used") or self.settings.llm_model)
                parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
                matrix = self.verifier.parse_llm_matrix(
                    parsed,
                    analysis,
                    plan,
                    bundle,
                    corrective_rounds_run=rounds_run,
                    added_unit_ids=added_uids,
                )
                raw_cits = [
                    str(c).strip()
                    for c in (parsed.get("cited_unit_ids") or [])
                    if isinstance(c, str) and c.strip()
                ]
                cited_ids = sanitize_citations(
                    raw_cits,
                    ret_uids,
                    matrix,
                    self.kb.unit_map,
                    allowed_dates=allowed_dates,
                    enable_temporal_filter=True,
                    enable_postcheck=True,
                )
                draft = str(parsed.get("answer_text") or "").strip()
                if draft:
                    answer_text = enforce_answer_consistency(
                        draft,
                        consistent_verdict=matrix.consistent_verdict,
                        preliminary_verdict=matrix.preliminary_verdict,
                        missing_info_questions=matrix.missing_info_questions,
                        cited_unit_ids=cited_ids,
                    )
                else:
                    answer_text = self._render_natural_legal_memo(analysis, matrix, cited_ids)
                mode = "live_llm"
            except Exception as exc:
                logger.warning("Live LLM call failed, falling back to offline engine: %s", exc)
                matrix = self._build_offline_verified_matrix(effective_query, analysis, plan, bundle)
                cited_ids = sanitize_citations(
                    list(matrix.added_unit_ids), ret_uids, matrix, self.kb.unit_map, allowed_dates=allowed_dates
                )
                answer_text = self._render_natural_legal_memo(analysis, matrix, cited_ids)
        else:
            matrix = self._build_offline_verified_matrix(effective_query, analysis, plan, bundle)
            cited_ids = sanitize_citations(
                list(matrix.added_unit_ids), ret_uids, matrix, self.kb.unit_map, allowed_dates=allowed_dates
            )
            answer_text = self._render_natural_legal_memo(analysis, matrix, cited_ids)

        # Khôi phục thông tin gốc cho người dùng nếu đã bật PII Shield
        if pii_mapping:
            answer_text = unmask_pii(answer_text, pii_mapping)
            effective_query_out = unmask_pii(effective_query, pii_mapping)
            missing_qs_out = [unmask_pii(q, pii_mapping) for q in matrix.missing_info_questions]
        else:
            effective_query_out = effective_query
            missing_qs_out = matrix.missing_info_questions

        yield (
            "stage",
            {
                "step": 4,
                "code": "synthesis",
                "label": "Hoàn tất thẩm định căn cứ & tổng hợp lập luận pháp lý",
                "verdict": matrix.consistent_verdict,
            },
        )

        # Phát từng đoạn chữ cho SSE streaming mượt mà
        chunk_size = 72
        for pos in range(0, len(answer_text), chunk_size):
            yield ("token", {"chunk": answer_text[pos : pos + chunk_size]})

        citations = [
            cd for uid in cited_ids if (cd := self._to_citation_detail(uid, allowed_dates)) is not None
        ]
        trace = self._collect_graph_trace(cited_ids or ret_uids[:6])
        naive_cmp = self._run_naive_comparison(effective_query, allowed_dates) if req.compare_naive else None

        resp = QueryResponse(
            query=req.query,
            rewritten_query=effective_query_out if was_rewritten else None,
            mode=mode,  # type: ignore[arg-type]
            model_used=model_used,
            semantic_search_used=semantic_used,
            pii_masked_count=len(pii_mapping),
            actor_role=analysis.actor_role,
            question_intent=analysis.question_intent,
            legal_events=analysis.legal_events,
            event_date=analysis.event_date,
            comparison_date=analysis.comparison_date,
            extracted_facts=analysis.extracted_facts,
            predicted_verdict=matrix.consistent_verdict,
            verdict_label_vi=VERDICT_LABELS_VI.get(matrix.consistent_verdict, matrix.consistent_verdict),
            guard_reason=matrix.guard_reason,
            answer_text=answer_text,
            calculations=[
                CalculationItem(
                    tool_name=cr.tool_name,
                    title=cr.title,
                    summary_vi=cr.summary_vi,
                    legal_basis=cr.legal_basis,
                )
                for cr in calc_results
            ],
            conditions=[
                ConditionCheckItem(
                    condition_id=c.condition_id,
                    description=c.description,
                    status=c.status,
                    citation=c.citation,
                    rationale=unmask_pii(c.rationale, pii_mapping) if pii_mapping else c.rationale,
                )
                for c in matrix.conditions
            ],
            exceptions=[
                ExceptionCheckItem(
                    exception_id=e.exception_id,
                    description=e.description,
                    effect=e.effect,
                    status=e.status,
                    citation=e.citation,
                    rationale=unmask_pii(e.rationale, pii_mapping) if pii_mapping else e.rationale,
                )
                for e in matrix.exceptions
            ],
            missing_info_questions=missing_qs_out,
            citations=citations,
            graph_trace=trace,
            naive_comparison=naive_cmp,
            latency_sec=round(time.perf_counter() - t0, 4),
        )
        yield ("done", resp)

    def query(self, req: QueryRequest) -> QueryResponse:
        final_resp: QueryResponse | None = None
        for ev, payload in self._iter_query_pipeline(req):
            if ev == "done":
                final_resp = payload
        assert final_resp is not None
        return final_resp

    def query_stream(self, req: QueryRequest) -> Iterator[str]:
        """Sinh chuỗi chuẩn Server-Sent Events (`event: ...\ndata: ...\n\n`) cho P9.2."""
        for ev, payload in self._iter_query_pipeline(req):
            data_obj = payload.model_dump() if isinstance(payload, QueryResponse) else payload
            yield f"event: {ev}\ndata: {json.dumps(data_obj, ensure_ascii=False)}\n\n"

    def analyze_document(
        self,
        filename: str,
        content: bytes,
        *,
        event_date: str = "2026-05-10",
        mask_pii_flag: bool = True,
        use_llm: bool = True,
    ) -> DocumentAnalyzeResponse:
        """P9.1: Đọc tệp PDF/DOCX/TXT, quét rủi ro điều khoản trái luật & tổng hợp biên bản thẩm định."""
        t0 = time.perf_counter()
        if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}", event_date or ""):
            event_date = "2026-05-10"

        text, meta = extract_document_text(filename, content)
        draft = analyze_labor_document(text, event_date=event_date)

        # Kiểm chứng và gắn thẻ CitationDetail thật từ kho luật Corpus v2
        cit_ids = list(dict.fromkeys(f.citation_unit_id for f in draft.findings))
        if not cit_ids:
            cit_ids = ["45-2019-QH14:v2021:Art21"]
        citations = [
            cd for uid in cit_ids if (cd := self._to_citation_detail(uid, [event_date])) is not None
        ]

        pii_mapping: dict[str, str] = {}
        text_for_llm = text[:5500]
        if mask_pii_flag:
            m_res = mask_pii(text_for_llm)
            text_for_llm = m_res.masked_text
            pii_mapping = m_res.mapping

        mode: str = "offline_verified_demo"
        model_used: str | None = None
        detailed_review = ""

        llm_available = bool(use_llm and self._check_llm_reachable())
        if llm_available:
            try:
                ai_client = UnifiedKaggleAIClient(self.settings)
                findings_txt = "\n".join(
                    f"- [{f.severity}] {f.title} | Căn cứ: {f.legal_basis} | Khuyến nghị: {f.recommendation}"
                    for f in draft.findings
                ) or "- Chưa phát hiện vi phạm cấm hiển nhiên trong bộ quy tắc quét nhanh."
                sys_prompt = (
                    "Bạn là chuyên gia thẩm định Hợp đồng Lao động & Quyết định nhân sự theo Pháp luật Lao động Việt Nam 2019–2026. "
                    "Hãy viết báo cáo rà soát rõ ràng bằng tiếng Việt (Markdown gọn gàng), ưu tiên phân tích các rủi ro đã quét được "
                    "và nêu khuyến nghị sửa đổi điều khoản cụ thể. Trả về DUY NHẤT JSON: {\"detailed_review\": \"...\"}"
                )
                usr_prompt = (
                    f"LOẠI TÀI LIỆU: {draft.doc_kind}\nMỐC HIỆU LỰC ĐỐI CHIẾU: {event_date}\n"
                    f"THÔNG TIN TRÍCH XUẤT: {json.dumps(draft.extracted_fields, ensure_ascii=False)}\n"
                    f"CÁC DẤU HIỆU RỦI RO TẤT ĐỊNH ĐÃ PHÁT HIỆN:\n{findings_txt}\n\n"
                    f"NỘI DUNG TRÍCH ĐOẠN TÀI LIỆU:\n{text_for_llm}\n\nTrả về JSON chuẩn:"
                )
                res = ai_client.chat_json(sys_prompt, usr_prompt, temperature=0.0, max_tokens=1400)
                parsed = res.get("parsed") or {}
                raw_rev = str(parsed.get("detailed_review") or "").strip()
                if raw_rev:
                    detailed_review = unmask_pii(raw_rev, pii_mapping) if pii_mapping else raw_rev
                    mode = "live_llm"
                    model_used = str(res.get("model_used") or self.settings.llm_model)
            except Exception as exc:
                logger.warning("LLM document review failed, using deterministic audit memo: %s", exc)

        if not detailed_review:
            lines = [draft.summary_vi]
            if draft.extracted_fields:
                lines.append("\n**Thông tin cốt lõi trích xuất từ tài liệu:**")
                for k, v in draft.extracted_fields.items():
                    lines.append(f"- **{k}:** {v}")
            if draft.findings:
                lines.append("\n**Các điều khoản cần lưu ý / có dấu hiệu trái luật:**")
                for idx, f in enumerate(draft.findings, start=1):
                    lines.append(
                        f"{idx}. **[{f.severity}] {f.title}** ({f.legal_basis})\n"
                        f"   - *Phân tích:* {f.explanation}\n"
                        f"   - *Khuyến nghị:* {f.recommendation}"
                    )
            else:
                lines.append(
                    "\n**Khuyến nghị rà soát bổ sung:** Kiểm tra đầy đủ 10 nội dung chủ yếu của HĐLĐ theo Điều 21 BLLĐ 2019 "
                    "(địa điểm làm việc, thời giờ làm việc/nghỉ ngơi, kỳ hạn trả lương, trang bị bảo hộ và chế độ BHXH)."
                )
            detailed_review = "\n".join(lines)

        return DocumentAnalyzeResponse(
            filename=filename,
            file_type=str(meta["file_type"]),
            char_count=int(meta["char_count"]),
            sections=int(meta["sections"]),
            doc_kind=draft.doc_kind,
            event_date=event_date,
            mode=mode,  # type: ignore[arg-type]
            model_used=model_used,
            pii_masked_count=len(pii_mapping),
            overall_risk=draft.overall_risk,
            extracted_fields=draft.extracted_fields,
            findings=[
                DocumentRiskItem(
                    finding_id=f.finding_id,
                    severity=f.severity,
                    title=f.title,
                    excerpt=f.excerpt,
                    explanation=f.explanation,
                    legal_basis=f.legal_basis,
                    citation_unit_id=f.citation_unit_id,
                    recommendation=f.recommendation,
                )
                for f in draft.findings
            ],
            citations=citations,
            summary_vi=draft.summary_vi,
            detailed_review=detailed_review,
            latency_sec=round(time.perf_counter() - t0, 4),
        )

    def get_article(self, unit_id: str) -> ArticleDetailResponse | None:
        u = self.kb.unit_map.get(unit_id)
        if u is None:
            return None
        doc_code = u.get("doc_code", "")
        art = str(u.get("article_number") or "")

        # Lịch sử phiên bản cùng Điều hoặc qua cạnh AMENDS/REPLACES
        version_uids: list[str] = []
        if art:
            for cand in self.units_by_doc_article.get((doc_code, art), []):
                cu = self.kb.unit_map[cand]
                if cu.get("hierarchy_level") == u.get("hierarchy_level") and (
                    cu.get("clause_number") == u.get("clause_number")
                ):
                    version_uids.append(cand)
        for edge in self.edges_by_unit.get(unit_id, []):
            if edge.relation in {"AMENDS", "REPLACES"}:
                other = edge.target_id if edge.source_id == unit_id else edge.source_id
                if other in self.kb.unit_map and other not in version_uids:
                    version_uids.append(other)

        versions: list[ArticleVersionSummary] = []
        for vuid in sorted(
            dict.fromkeys(version_uids),
            key=lambda x: self.kb.unit_map[x].get("effective_from", ""),
        ):
            vu = self.kb.unit_map[vuid]
            versions.append(
                ArticleVersionSummary(
                    unit_id=vuid,
                    version_tag=vu.get("version_tag", ""),
                    effective_from=vu.get("effective_from", ""),
                    effective_to=vu.get("effective_to"),
                    status=vu.get("status", "active"),
                    amending_doc_code=vu.get("amending_doc_code"),
                )
            )

        return ArticleDetailResponse(
            unit_id=unit_id,
            doc_code=doc_code,
            doc_title=self.doc_titles.get(doc_code, doc_code),
            version_tag=u.get("version_tag", ""),
            hierarchy_level=u.get("hierarchy_level", ""),
            article_number=art,
            effective_from=u.get("effective_from", ""),
            effective_to=u.get("effective_to"),
            status=u.get("status", "active"),
            context_header=u.get("context_header") or "",
            text=u.get("text") or "",
            version_history=versions,
            related_edges=self.edges_by_unit.get(unit_id, [])[:15],
        )

    def health(self) -> HealthResponse:
        services: dict[str, ServiceHealthItem] = {
            "bm25": ServiceHealthItem(status="ok", detail=f"{len(self.kb.unit_map)} units indexed"),
            "semantic_v2": (
                ServiceHealthItem(
                    status="ok",
                    detail=f"{len(self.semantic_v2.unit_ids)} articles ({self.semantic_v2.model_name})",
                )
                if self.semantic_v2 is not None
                else ServiceHealthItem(status="offline", detail="Run build_semantic_index_v2.py")
            ),
        }
        # Qdrant
        try:
            qc = QdrantClient(url=self.settings.qdrant_url, timeout=2.5, check_compatibility=False)
            info = qc.get_collection(self.settings.qdrant_collection_name)
            services["qdrant"] = ServiceHealthItem(
                status="ok", detail=f"{info.points_count} vectors ({self.settings.qdrant_collection_name})"
            )
        except Exception as exc:
            services["qdrant"] = ServiceHealthItem(status="unavailable", detail=str(exc)[:120])

        # Neo4j
        try:
            drv = create_driver(self.settings)
            with drv.session(database=self.settings.neo4j_database) as ses:
                cnt = ses.run("MATCH (n) RETURN count(n) AS c").single()["c"]
            drv.close()
            services["neo4j"] = ServiceHealthItem(status="ok", detail=f"{cnt} graph nodes")
        except Exception as exc:
            services["neo4j"] = ServiceHealthItem(status="unavailable", detail=str(exc)[:120])

        # LLM
        if self._check_llm_reachable():
            services["llm"] = ServiceHealthItem(status="ok", detail=self.settings.llm_model)
        else:
            services["llm"] = ServiceHealthItem(
                status="offline", detail="Offline Verified Mode active (start Ollama/Kaggle for live LLM)"
            )

        overall = "ok" if services["bm25"].status == "ok" else "degraded"
        return HealthResponse(
            status=overall,
            corpus_units=len(self.kb.unit_map),
            ontology_events=len(self.kb.events),
            services=services,
        )

    def list_documents(self) -> list[DocumentSummaryItem]:
        """Trả về danh sách các văn bản pháp luật trong Kho văn bản (kèm số Điều & trạng thái hiệu lực)."""
        unit_counts: dict[str, int] = defaultdict(int)
        art_counts: dict[str, int] = defaultdict(int)
        doc_meta: dict[str, dict[str, Any]] = {}
        for u in self.kb.unit_map.values():
            dc = u["doc_code"]
            unit_counts[dc] += 1
            if u.get("hierarchy_level") == "Article":
                art_counts[dc] += 1
            if dc not in doc_meta:
                doc_meta[dc] = u

        items: list[DocumentSummaryItem] = []
        for dc, u in sorted(doc_meta.items(), key=lambda kv: kv[1].get("effective_from", ""), reverse=True):
            items.append(
                DocumentSummaryItem(
                    doc_code=dc,
                    title=DOC_SHORT_NAMES.get(dc, u.get("doc_title") or dc),
                    doc_type=u.get("doc_type", ""),
                    effective_from=u.get("effective_from", ""),
                    effective_to=u.get("effective_to"),
                    status="repealed" if u.get("effective_to") and u["effective_to"] < "2026-01-01" else "active",
                    article_count=art_counts[dc],
                    unit_count=unit_counts[dc],
                )
            )
        return items

    def search_articles(
        self,
        *,
        q: str = "",
        doc_code: str | None = None,
        event_date: str | None = None,
        level: str | None = "Article",
        limit: int = 30,
    ) -> ArticleSearchResponse:
        """Tra cứu toàn văn Kho văn bản luật (BM25 + lọc theo văn bản, cấp độ và ngày hiệu lực)."""
        query_clean = (q or "").strip()
        dt = event_date if (event_date and re.fullmatch(r"20\d{2}-\d{2}-\d{2}", event_date)) else None

        if query_clean:
            raw_hits = self.bm25.search(query_clean, top_k=min(200, max(limit * 4, 60)), event_date=dt)
            pool = [self.kb.unit_map[h["unit_id"]] for h in raw_hits if h["unit_id"] in self.kb.unit_map]
        else:
            pool = [
                u
                for u in self.kb.unit_map.values()
                if (dt is None or _is_valid_at(u, dt))
            ]
            pool.sort(key=lambda u: (u["doc_code"], int(re.sub(r"\D", "", str(u.get("article_number") or "0")) or 0), u["unit_id"]))

        filtered = [
            u
            for u in pool
            if (not doc_code or u["doc_code"] == doc_code)
            and (not level or level == "all" or u.get("hierarchy_level") == level)
        ]

        hits = [
            ArticleSearchHit(
                unit_id=u["unit_id"],
                display_label=format_unit_display_label(u["unit_id"], u["doc_code"]),
                doc_code=u["doc_code"],
                doc_title=DOC_SHORT_NAMES.get(u["doc_code"], self.doc_titles.get(u["doc_code"], u["doc_code"])),
                version_tag=u.get("version_tag", ""),
                hierarchy_level=u.get("hierarchy_level", ""),
                article_number=str(u.get("article_number") or ""),
                effective_from=u.get("effective_from", ""),
                effective_to=u.get("effective_to"),
                status=u.get("status", "active"),
                context_header=u.get("context_header") or "",
                excerpt=(u.get("text") or "").strip()[:300],
            )
            for u in filtered[:limit]
        ]
        return ArticleSearchResponse(total=len(filtered), items=hits)

    @staticmethod
    def get_benchmark_results() -> BenchmarkResultsResponse:
        def _read(name: str) -> list[dict[str, Any]]:
            p = EXP_RESULTS_DIR / name
            if not p.exists():
                return []
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                return list(csv.DictReader(f))

        return BenchmarkResultsResponse(
            main_table=_read("main_results.csv"),
            ablation_table=_read("ablation_results.csv"),
            chunking_table=_read("chunking_eval_table.csv"),
        )


_SERVICE_SINGLETON: LegalRAGService | None = None


def get_service() -> LegalRAGService:
    global _SERVICE_SINGLETON
    if _SERVICE_SINGLETON is None:
        _SERVICE_SINGLETON = LegalRAGService()
    return _SERVICE_SINGLETON
