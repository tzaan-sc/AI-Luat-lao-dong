"""P10.2 — Xây dựng & Kiểm định Bộ Benchmark Ngoài phân phối OOD-50 (`data/benchmark/ood_50.jsonl`).

Đặc điểm khoa học:
  - Tách biệt 100% khỏi `dev.jsonl` (50 câu) và `test.jsonl` (150 câu) của Phase 5.
  - Phủ rộng các chủ đề thực tiễn ngoài phạm vi "chấm dứt hợp đồng" ban đầu và khai thác
    trực tiếp 14 văn bản Corpus v2: làm thêm giờ, thử việc, lương tối thiểu vùng 2025 vs 2026,
    phạt hành chính NĐ 12/2022, BHXH 41/2024 & NĐ 158/2025, ATVSLĐ 84/2015, Công đoàn 50/2024,
    HĐLĐ điện tử NĐ 337/2025, tranh chấp lao động Điều 188–190 và nghĩa vụ bồi hoàn đào tạo Điều 62.
  - Kiểm định tự động 100% theo JSON Schema + `audit_items()` + Zero Overlap với `dev`/`test`.

Cách chạy:
    uv run python scripts/build_ood_50.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_benchmark import audit_items, load_legal_units
from validate_data import SCHEMA_MAP, validate_jsonl

OUT_PATH = PROJECT_ROOT / "data" / "benchmark" / "ood_50.jsonl"
DEV_PATH = PROJECT_ROOT / "data" / "benchmark" / "dev.jsonl"
TEST_PATH = PROJECT_ROOT / "data" / "benchmark" / "test.jsonl"


def _item(
    idx: int,
    *,
    category: str,
    actor_role: str,
    query: str,
    event_date: str,
    gold_verdict: str,
    gold_citations: list[str],
    gold_answer_summary: str,
    comparison_date: str | None = None,
    is_underspecified: bool = False,
    conditions: list[dict[str, Any]] | None = None,
    exceptions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "id": f"OOD_{idx:03d}",
        "split": "ood",
        "category": category,
        "actor_role": actor_role,
        "query": query,
        "event_date": event_date,
        "comparison_date": comparison_date,
        "is_underspecified": is_underspecified,
        "gold_verdict": gold_verdict,
        "gold_citations": gold_citations,
        "required_conditions": conditions or [
            {
                "condition_id": f"C_OOD_{idx:03d}",
                "description": gold_answer_summary[:140],
                "expected_status": (
                    "NOT_APPLICABLE"
                    if gold_verdict == "FACTUAL_EXPLANATION"
                    else (
                        "MISSING_INFO"
                        if gold_verdict == "CONDITIONAL_NEED_INFO"
                        else ("VIOLATED" if gold_verdict == "ILLEGAL" else "SATISFIED")
                    )
                ),
                "supporting_citation": gold_citations[0],
            }
        ],
        "applicable_exceptions": exceptions or [],
        "gold_answer_summary": gold_answer_summary,
        "verification_notes": f"OOD-50 verified against Corpus v2 at {event_date}.",
    }


def build_ood_50_items() -> list[dict[str, Any]]:
    return [
        # --- Q1_lookup (10 câu): Tra cứu đa chủ đề Corpus v2 ---
        _item(
            1,
            category="Q1_lookup",
            actor_role="employee",
            query="Thời gian thử việc tối đa đối với vị trí nhân viên kỹ thuật có trình độ cao đẳng là bao nhiêu ngày và mức lương thử việc tối thiểu bằng bao nhiêu phần trăm?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art25", "45-2019-QH14:v2021:Art26"],
            gold_answer_summary="Theo Điều 25 và Điều 26 BLLĐ 2019, công việc có chức danh nghề nghiệp cần trình độ cao đẳng trở lên thử việc không quá 60 ngày; lương thử việc ít nhất bằng 85% mức lương của công việc đó.",
        ),
        _item(
            2,
            category="Q1_lookup",
            actor_role="employee",
            query="Làm thêm giờ vào ngày nghỉ lễ, tết có hưởng lương theo quy định Bộ luật Lao động 2019 được tính tối thiểu bao nhiêu phần trăm đơn giá tiền lương?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art98"],
            gold_answer_summary="Theo khoản 1 Điều 98 BLLĐ 2019, làm thêm giờ vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương được trả ít nhất bằng 300% chưa kể tiền lương ngày lễ, tết đối với NLĐ hưởng lương ngày.",
        ),
        _item(
            3,
            category="Q1_lookup",
            actor_role="employee",
            query="Người lao động làm việc trong điều kiện bình thường đủ 12 tháng cho một công ty thì được nghỉ hằng năm bao nhiêu ngày và có cộng thêm theo thâm niên không?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art113", "45-2019-QH14:v2021:Art114"],
            gold_answer_summary="Theo Điều 113 BLLĐ 2019, NLĐ làm đủ 12 tháng trong điều kiện bình thường được nghỉ hằng năm 12 ngày làm việc hưởng nguyên lương; theo Điều 114, cứ đủ 05 năm làm việc cho một NSDLĐ thì được tăng thêm 01 ngày.",
        ),
        _item(
            4,
            category="Q1_lookup",
            actor_role="employer",
            query="Pháp luật quy định các hình thức xử lý kỷ luật lao động hợp pháp gồm những hình thức nào? Có được phạt tiền thay cho kỷ luật không?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art124", "45-2019-QH14:v2021:Art127"],
            gold_answer_summary="Điều 124 BLLĐ 2019 quy định 4 hình thức kỷ luật: khiển trách; kéo dài thời hạn nâng lương không quá 06 tháng; cách chức; sa thải. Khoản 2 Điều 127 nghiêm cấm phạt tiền, cắt lương thay xử lý kỷ luật.",
        ),
        _item(
            5,
            category="Q1_lookup",
            actor_role="employee",
            query="Thời hiệu yêu cầu hòa giải viên lao động giải quyết tranh chấp và thời hiệu khởi kiện tại Tòa án nhân dân đối với tranh chấp về bị xử lý kỷ luật sa thải là bao lâu?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art190", "45-2019-QH14:v2021:Art188"],
            gold_answer_summary="Theo Điều 190 BLLĐ 2019, thời hiệu yêu cầu hòa giải viên lao động là 06 tháng và thời hiệu yêu cầu Tòa án giải quyết là 01 năm kể từ ngày phát hiện hành vi; tranh chấp về sa thải không bắt buộc qua hòa giải.",
        ),
        _item(
            6,
            category="Q1_lookup",
            actor_role="both",
            query="Khi người sử dụng lao động giao kết hợp đồng lao động với người từ đủ 15 đến dưới 18 tuổi hoặc giữ bản chính giấy tờ tùy thân của nhân viên thì mức xử phạt hành chính theo Nghị định 12/2022/NĐ-CP thế nào?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art17", "12-2022-ND-CP:v2022:Art09"],
            gold_answer_summary="Điều 17 BLLĐ 2019 cấm giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ hoặc buộc đặt cọc tiền; Điều 9 NĐ 12/2022/NĐ-CP quy định mức phạt tiền hành chính từ 20.000.000 đến 25.000.000 đồng (cá nhân; tổ chức gấp đôi) đối với hành vi giữ bản chính giấy tờ tùy thân.",
        ),
        _item(
            7,
            category="Q1_lookup",
            actor_role="employee",
            query="Theo Luật An toàn, vệ sinh lao động 2015, khi người lao động bị tai nạn lao động mà không do lỗi của chính họ thì công ty có trách nhiệm thanh toán chi phí y tế và tiền lương trong thời gian điều trị như thế nào?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["84-2015-QH13:v2016:Art38"],
            gold_answer_summary="Theo Điều 38 Luật ATVSLĐ 84/2015/QH13, NSDLĐ phải kịp thời sơ cứu, cấp cứu, thanh toán chi phí y tế không được BHYT chi trả (hoặc toàn bộ nếu chưa tham gia BHYT), trả đủ tiền lương trong thời gian điều trị và bồi thường theo mức suy giảm khả năng lao động.",
        ),
        _item(
            8,
            category="Q1_lookup",
            actor_role="employee",
            query="Theo Luật Bảo hiểm xã hội 2024 có hiệu lực từ 01/07/2025, thời gian hưởng chế độ ốm đau tối đa trong một năm đối với người làm việc trong điều kiện bình thường được tính ra sao?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["41-2024-QH15:v2025:Art43"],
            gold_answer_summary="Theo Điều 43 Luật BHXH 41/2024/QH15, trong điều kiện bình thường NLĐ được nghỉ ốm tối đa 30 ngày/năm (đóng < 15 năm), 40 ngày (từ đủ 15 đến < 30 năm), 60 ngày (từ đủ 30 năm trở lên).",
        ),
        _item(
            9,
            category="Q1_lookup",
            actor_role="both",
            query="Khi doanh nghiệp chậm đóng hoặc trốn đóng bảo hiểm xã hội bắt buộc trong năm 2026 theo Luật BHXH 2024, biện pháp xử lý tài chính gồm những gì?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["41-2024-QH15:v2025:Art40", "41-2024-QH15:v2025:Art41"],
            gold_answer_summary="Theo Điều 40 và Điều 41 Luật BHXH 41/2024/QH15, NSDLĐ chậm/trốn đóng phải đóng đủ số tiền thiếu cộng tiền lãi/tiền phạt 0,03%/ngày tính trên số tiền và số ngày chậm/trốn đóng, cùng chế tài xử phạt hành chính hoặc truy cứu trách nhiệm hình sự.",
        ),
        _item(
            10,
            category="Q1_lookup",
            actor_role="both",
            query="Hợp đồng lao động điện tử được giao kết qua phương tiện điện tử trong năm 2026 theo Nghị định 337/2025/NĐ-CP có giá trị pháp lý và cách thức chuyển đổi từ bản giấy ra sao?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["337-2025-ND-CP:v2026:Art07", "337-2025-ND-CP:v2026:Art08"],
            gold_answer_summary="Theo Điều 7 và Điều 8 NĐ 337/2025/NĐ-CP (hiệu lực từ 01/01/2026), HĐLĐ điện tử giao kết đúng phương thức có giá trị pháp lý như bản giấy và hai bên được chuyển đổi qua lại giữa HĐLĐ điện tử và văn bản giấy theo điều kiện quy định.",
        ),

        # --- Q2_condition (10 câu): Kiểm tra điều kiện hợp pháp/vi phạm ---
        _item(
            11,
            category="Q2_condition",
            actor_role="employer",
            query="Công ty A yêu cầu nhân viên B làm thêm 4 giờ mỗi ngày sau giờ hành chính trong suốt một tháng để kịp tiến độ dự án và đe dọa sa thải nếu từ chối. Hành vi của công ty A có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art107", "45-2019-QH14:v2021:Art108", "45-2019-QH14:v2021:Art125"],
            gold_answer_summary="Trái pháp luật: Làm thêm giờ bắt buộc phải có sự đồng ý của NLĐ (Điều 107.2.a, trừ trường hợp đặc biệt Điều 108) và không vượt trần 50%/ngày, 40 giờ/tháng; từ chối làm thêm trái luật không phải căn cứ sa thải tại Điều 125.",
        ),
        _item(
            12,
            category="Q2_condition",
            actor_role="employer",
            query="Tháng 05/2026, một công ty công nghệ tại Quận 1, TP. HCM (Vùng I) ký hợp đồng lao động toàn thời gian với nhân viên văn phòng mức lương chính thức 5.000.000 đồng/tháng và không có phụ cấp nào khác. Mức lương này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["293-2025-ND-CP:v2026:Art03", "45-2019-QH14:v2021:Art90"],
            gold_answer_summary="Trái pháp luật: Tại thời điểm tháng 05/2026, NĐ 293/2025/NĐ-CP quy định mức lương tối thiểu Vùng I là 5.310.000 đồng/tháng; trả 5.000.000 đồng/tháng thấp hơn mức tối thiểu vùng là vi phạm Điều 90 BLLĐ 2019 và Điều 3 NĐ 293/2025.",
        ),
        _item(
            13,
            category="Q2_condition",
            actor_role="employer",
            query="Một doanh nghiệp tại Hà Nội (Vùng I) đưa điều khoản vào nội quy lao động và trừ thẳng 500.000 đồng vào tiền lương tháng 04/2026 đối với nhân viên đi làm muộn 2 lần thay cho hình thức xử lý kỷ luật. Việc làm này có đúng pháp luật không?",
            event_date="2026-04-15",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art127", "12-2022-ND-CP:v2022:Art19"],
            gold_answer_summary="Trái pháp luật: Khoản 2 Điều 127 BLLĐ 2019 nghiêm cấm dùng hình thức phạt tiền, cắt lương thay cho việc xử lý kỷ luật lao động; hành vi này còn bị xử phạt hành chính theo Điều 19 NĐ 12/2022/NĐ-CP.",
        ),
        _item(
            14,
            category="Q2_condition",
            actor_role="employer",
            query="Công ty yêu cầu ứng viên tốt nghiệp đại học phải thử việc 90 ngày với mức lương thử việc bằng 75% mức lương chính thức của vị trí nhân viên phân tích dữ liệu (không phải người quản lý doanh nghiệp). Điều khoản này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art25", "45-2019-QH14:v2021:Art26"],
            gold_answer_summary="Trái pháp luật: Với vị trí cần trình độ từ cao đẳng trở lên không phải quản lý doanh nghiệp, thử việc tối đa 60 ngày (Điều 25) và lương thử việc tối thiểu 85% lương chính thức (Điều 26).",
        ),
        _item(
            15,
            category="Q2_condition",
            actor_role="employer",
            query="Khi tuyển dụng nhân viên kế toán ký HĐLĐ xác định thời hạn 12 tháng vào tháng 03/2026, công ty giữ bản chính bằng tốt nghiệp đại học và căn cước công dân của người lao động trong suốt thời gian làm việc để tránh nghỉ ngang. Việc này có đúng luật không?",
            event_date="2026-03-15",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art17", "12-2022-ND-CP:v2022:Art09"],
            gold_answer_summary="Trái pháp luật: Khoản 1 Điều 17 BLLĐ 2019 nghiêm cấm NSDLĐ giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ của NLĐ khi giao kết và thực hiện HĐLĐ; bị xử phạt theo Điều 9 NĐ 12/2022/NĐ-CP.",
        ),
        _item(
            16,
            category="Q2_condition",
            actor_role="employer",
            query="Công ty và nhân viên ký hợp đồng lao động xác định thời hạn 12 tháng làm việc toàn thời gian nhưng thỏa thuận bằng miệng là không đóng bảo hiểm xã hội bắt buộc mà quy đổi tiền BHXH cộng thẳng vào lương hằng tháng. Thỏa thuận này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art168", "41-2024-QH15:v2025:Art02"],
            gold_answer_summary="Trái pháp luật: NLĐ làm việc theo HĐLĐ xác định thời hạn từ đủ 01 tháng trở lên thuộc đối tượng bắt buộc tham gia BHXH theo Điều 168 BLLĐ 2019 và Điều 2 Luật BHXH 41/2024/QH15; hai bên không được thỏa thuận né đóng.",
        ),
        _item(
            17,
            category="Q2_condition",
            actor_role="employer",
            query="Doanh nghiệp cử nhân viên đi học khóa đào tạo chuyên môn nước ngoài có ký hợp đồng đào tạo nghề hợp lệ kèm chứng từ chi phí rõ ràng, trong đó cam kết làm việc 24 tháng sau khi hoàn thành. Nhân viên tự ý xin nghỉ việc sau 6 tháng thì doanh nghiệp có quyền yêu cầu hoàn trả chi phí đào tạo không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art62", "45-2019-QH14:v2021:Art40"],
            gold_answer_summary="Đúng pháp luật: Theo Điều 62 BLLĐ 2019, khi hai bên có hợp đồng đào tạo nghề đáp ứng đủ điều kiện và NLĐ không làm việc đủ thời hạn cam kết, NSDLĐ có quyền yêu cầu hoàn trả chi phí đào tạo hợp lệ theo thỏa thuận.",
        ),
        _item(
            18,
            category="Q2_condition",
            actor_role="employer",
            query="Nhân viên kỹ thuật đồng ý bằng văn bản làm thêm 2 giờ mỗi ngày (ngày làm bình thường 8 giờ) trong 10 ngày cao điểm của tháng 04/2026 (tổng 20 giờ/tháng, tổng từ đầu năm dưới 100 giờ) và được trả 150% lương theo Điều 98. Việc tổ chức làm thêm này có đúng luật không?",
            event_date="2026-04-20",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art107", "45-2019-QH14:v2021:Art98"],
            gold_answer_summary="Đúng pháp luật: Đáp ứng cả sự đồng ý của NLĐ và nằm trong giới hạn tối đa ≤ 50% giờ làm/ngày (≤ 4h/ngày), ≤ 40 giờ/tháng, ≤ 200 giờ/năm tại Điều 107 BLLĐ 2019, đồng thời trả đủ 150% lương giờ ngày thường theo Điều 98.",
        ),
        _item(
            19,
            category="Q2_condition",
            actor_role="employer",
            query="Nhân viên tự ý nghỉ việc liên tục 07 ngày làm việc không có lý do chính đáng. Công ty gửi thông báo triệu tập họp kỷ luật đúng trước 05 ngày làm việc, có sự tham gia của đại diện công đoàn cơ sở và NLĐ, biên bản đầy đủ trong thời hiệu 1 tháng rồi ban hành quyết định sa thải. Quyết định này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art125", "45-2019-QH14:v2021:Art122", "145-2020-ND-CP:v2021:Art70"],
            gold_answer_summary="Đúng pháp luật: Bỏ việc 05 ngày làm việc cộng dồn trong 30 ngày không lý do chính đáng thuộc căn cứ sa thải tại khoản 4 Điều 125 BLLĐ 2019; trình tự, thời hạn báo trước 5 ngày làm việc (NĐ 145 Điều 70) và thời hiệu (Điều 123) đều được tuân thủ.",
        ),
        _item(
            20,
            category="Q2_condition",
            actor_role="employer",
            query="Doanh nghiệp muốn họp xử lý kỷ luật sa thải nhân viên vi phạm nhưng chỉ gửi giấy mời họp qua email vào buổi sáng để chiều cùng ngày tiến hành họp luôn mà không báo trước 05 ngày làm việc và không mời tổ chức đại diện NLĐ tại cơ sở. Trình tự này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["145-2020-ND-CP:v2021:Art70", "45-2019-QH14:v2021:Art122"],
            gold_answer_summary="Trái pháp luật: Khoản 2 Điều 70 NĐ 145/2020/NĐ-CP bắt buộc thông báo trước ít nhất 05 ngày làm việc trước ngày họp xử lý kỷ luật, và Điều 122 BLLĐ 2019 bắt buộc sự tham gia của tổ chức đại diện NLĐ tại cơ sở nếu có.",
        ),

        # --- Q3_exception (8 câu): Ngoại lệ ẩn, bảo vệ đặc biệt & thiếu dữ kiện ---
        _item(
            21,
            category="Q3_exception",
            actor_role="employer",
            query="Anh Tuấn là Phó Chủ tịch công đoàn cơ sở ký HĐLĐ 24 tháng hết hạn vào tháng 06/2026. Công ty tự ý ra thông báo không gia hạn và chấm dứt hợp đồng lao động với anh Tuấn mà không thỏa thuận bằng văn bản với ban chấp hành công đoàn cơ sở. Việc chấm dứt này có đúng luật không?",
            event_date="2026-06-15",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art177", "50-2024-QH15:v2025:Art28"],
            gold_answer_summary="Trái pháp luật: Theo khoản 3 Điều 177 BLLĐ 2019 và Điều 28 Luật Công đoàn 50/2024/QH15, NLĐ là cán bộ công đoàn không chuyên trách đang trong nhiệm kỳ được gia hạn HĐLĐ đến hết nhiệm kỳ; khi đơn phương chấm dứt/sa thải phải có thỏa thuận bằng văn bản với tổ chức đại diện NLĐ/công đoàn cấp trên.",
        ),
        _item(
            22,
            category="Q3_exception",
            actor_role="employee",
            query="Một người lao động làm nghề quản lý vận hành tàu bay (thuộc danh mục ngành nghề đặc thù) ký hợp đồng không xác định thời hạn, chủ động xin nghỉ việc báo trước 45 ngày vào tháng 05/2026 mà không thuộc trường hợp miễn báo trước. Thời hạn báo trước 45 ngày có đủ không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["145-2020-ND-CP:v2021:Art07", "45-2019-QH14:v2021:Art35"],
            gold_answer_summary="Không đủ hạn báo trước: Theo Điều 7 NĐ 145/2020/NĐ-CP hướng dẫn Điều 35 BLLĐ 2019, ngành nghề, công việc đặc thù (như thành viên tổ lái tàu bay, trưởng phòng doanh nghiệp lớn...) phải báo trước ít nhất 120 ngày đối với HĐLĐ không xác định thời hạn.",
        ),
        _item(
            23,
            category="Q3_exception",
            actor_role="employer",
            query="Chị Lan có hành vi trộm cắp tài sản tại công ty bị lập biên bản quả tang, nhưng hiện chị Lan đang nghỉ thai sản và nuôi con 4 tháng tuổi. Công ty tiến hành họp kỷ luật và ra quyết định sa thải ngay trong tháng 05/2026 có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art122", "45-2019-QH14:v2021:Art137", "45-2019-QH14:v2021:Art123"],
            gold_answer_summary="Trái pháp luật: Khoản 4 Điều 122 và Khoản 3 Điều 137 BLLĐ 2019 tạm cấm xử lý kỷ luật lao động đối với NLĐ đang mang thai, nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi. Hết thời gian tạm cấm, công ty mới được xử lý kỷ luật (thời hiệu được gia hạn tối đa 60 ngày theo Điều 123.2).",
        ),
        _item(
            24,
            category="Q3_exception",
            actor_role="employer",
            query="Trận bão lũ lớn gây ngập nhà xưởng bất ngờ và đe dọa trực tiếp tính mạng công nhân tại kho hàng; công ty huy động nhân viên tăng ca 5 giờ để di dời hàng hóa và gia cố an toàn khẩn cấp mà chưa kịp xin sự đồng ý trước bằng văn bản. Việc huy động làm thêm giờ này có hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art108"],
            gold_answer_summary="Đúng pháp luật: Theo Điều 108 BLLĐ 2019, NSDLĐ có quyền yêu cầu NLĐ làm thêm giờ vào bất kỳ ngày nào mà không bị giới hạn về số giờ làm thêm theo Điều 107 và NLĐ không được từ chối trong trường hợp phòng ngừa, khắc phục hậu quả thiên tai, hỏa hoạn, dịch bệnh nguy hiểm, thảm họa.",
        ),
        _item(
            25,
            category="Q3_exception",
            actor_role="employee",
            query="Công ty ký HĐLĐ 24 tháng nhưng cố tình nợ lương của nhân viên Minh trọn 2 tháng liên tiếp mà không phải do thiên tai, hỏa hoạn. Anh Minh nghỉ việc ngay lập tức không báo trước 30 ngày vào ngày 10/05/2026. Anh Minh có vi phạm thời hạn báo trước không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art35:Cl2"],
            gold_answer_summary="Đúng pháp luật (được miễn báo trước): Theo điểm b khoản 2 Điều 35 BLLĐ 2019, NLĐ có quyền đơn phương chấm dứt HĐLĐ không cần báo trước nếu không được trả đủ lương hoặc trả lương không đúng thời hạn theo thỏa thuận (trừ bất khả kháng tại Điều 97.4).",
        ),
        _item(
            26,
            category="Q3_exception",
            actor_role="employee",
            query="Đợt mưa bão nặng khiến nhân viên có đơn gửi quản lý và thực tế bị cô lập giao thông, buộc phải nghỉ việc 03 ngày và công ty đã giữ mức lương tháng tối thiểu. Nếu xét kỹ trường hợp nghỉ vì thiên tai khách quan, công ty có được ghép vào tự ý bỏ việc 5 ngày để sa thải không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art125"],
            gold_answer_summary="Không hợp pháp nếu sa thải: Theo khoản 4 Điều 125 BLLĐ 2019, chỉ được sa thải khi NLĐ tự ý bỏ việc 05 ngày cộng dồn trong 30 ngày hoặc 20 ngày cộng dồn trong 365 ngày MÀ KHÔNG CÓ LÝ DO CHÍNH ĐÁNG; thiên tai/hỏa hoạn có xác nhận là lý do chính đáng.",
        ),
        _item(
            27,
            category="Q3_exception",
            actor_role="employer",
            query="Doanh nghiệp cho rằng nhân viên thường xuyên đi muộn nhưng khi chấm dứt hợp đồng lao động với lao động nữ đang mang thai, công ty cho phép người này nghỉ việc theo đúng thỏa thuận chấm dứt tự nguyện của hai bên lập thành văn bản. Việc chấm dứt theo thỏa thuận này có bị Điều 37 cấm không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art34", "45-2019-QH14:v2021:Art37"],
            gold_answer_summary="Đúng pháp luật: Khoản 3 Điều 37 BLLĐ 2019 chỉ cấm NSDLĐ ĐƠN PHƯƠNG chấm dứt HĐLĐ với lao động nữ mang thai/nuôi con nhỏ; trường hợp hai bên THỎA THUẬN chấm dứt HĐLĐ tự nguyện theo khoản 3 Điều 34 hoàn toàn hợp pháp.",
        ),
        _item(
            28,
            category="Q3_exception",
            actor_role="both",
            query="Công ty có được đơn phương chấm dứt hợp đồng với nhân viên do tái cơ cấu sáp nhập phòng ban và đã đóng bảo hiểm thất nghiệp suốt 5 năm? Hôm qua tôi nhận được quyết định cho nghỉ việc ngay. Quy trình công ty có đúng luật không?",
            event_date="2026-05-10",
            is_underspecified=True,
            gold_verdict="CONDITIONAL_NEED_INFO",
            gold_citations=["45-2019-QH14:v2021:Art42", "45-2019-QH14:v2021:Art44", "45-2019-QH14:v2021:Art47"],
            gold_answer_summary="Chưa đủ dữ kiện để kết luận dứt khoát: Khi cho thôi việc do thay đổi cơ cấu (Điều 42 BLLĐ 2019), cần làm rõ doanh nghiệp đã xây dựng Phương án sử dụng lao động (Điều 44), trao đổi với tổ chức đại diện NLĐ, thông báo trước 30 ngày cho UBND cấp tỉnh và trả trợ cấp mất việc làm (Điều 47) nếu có giai đoạn chưa đóng BHTN hay chưa.",
        ),

        # --- Q4_multihop (8 câu): Đa điều khoản + Tính toán + Underspecified ---
        _item(
            29,
            category="Q4_multihop",
            actor_role="employee",
            query="Chị Hoa làm việc chính thức từ 01/01/2018 đến 31/12/2025 (8 năm = 96 tháng), trong đó có tham gia bảo hiểm thất nghiệp liên tục 78 tháng (còn 18 tháng chưa tham gia BHTN). Mức lương bình quân 6 tháng liền kề là 12.000.000 đồng/tháng. Khi hai bên thỏa thuận chấm dứt HĐLĐ hợp lệ, chị Hoa được nhận trợ cấp thôi việc bao nhiêu?",
            event_date="2026-01-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art46", "145-2020-ND-CP:v2021:Art08"],
            gold_answer_summary="Thời gian tính trợ cấp thôi việc = 96 - 78 = 18 tháng = 1,5 năm (NĐ 145/2020 Điều 8); mỗi năm hưởng 0,5 tháng lương theo Điều 46 BLLĐ 2019 -> 1,5 × 0,5 × 12.000.000 = 9.000.000 đồng.",
        ),
        _item(
            30,
            category="Q4_multihop",
            actor_role="employee",
            query="Trong tháng 05/2026, anh Nam ký HĐLĐ 24 tháng, bị công ty đơn phương chấm dứt trái pháp luật khi còn 6 tháng hợp đồng (lương theo HĐLĐ 10.000.000 đồng/tháng), đồng thời công ty chưa báo trước 30 ngày. Trách nhiệm bồi thường tối thiểu gồm những khoản nào theo Điều 41 BLLĐ?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art41"],
            gold_answer_summary="Theo Điều 41 BLLĐ 2019, nếu không nhận lại làm việc: (1) trả tiền lương, đóng BHXH/BHYT/BHTN những ngày không được làm việc + ít nhất 2 tháng lương (và thêm ≥ 2 tháng nữa nếu hai bên thỏa thuận chấm dứt hẳn theo khoản 3 Điều 41); (2) bồi thường 30 ngày lương do vi phạm thời hạn báo trước; (3) trợ cấp thôi việc theo Điều 46 nếu đủ điều kiện.",
        ),
        _item(
            31,
            category="Q4_multihop",
            actor_role="employer",
            query="Công ty muốn áp dụng hình thức kỷ luật sa thải nhân viên X do tiết lộ bí mật kinh doanh xảy ra cách đây 10 tháng (đã lập biên bản xác minh đầy đủ, mời họp trước 5 ngày làm việc có công đoàn cơ sở tham gia, chị X không mang thai/nuôi con nhỏ). Việc sa thải lúc này còn trong thời hiệu và hợp pháp không?",
            event_date="2026-05-10",
            gold_verdict="LEGAL",
            gold_citations=["45-2019-QH14:v2021:Art123", "45-2019-QH14:v2021:Art125", "145-2020-ND-CP:v2021:Art70"],
            gold_answer_summary="Đúng pháp luật: Hành vi tiết lộ bí mật kinh doanh có thời hiệu xử lý kỷ luật lên tới 12 tháng theo khoản 1 Điều 123 BLLĐ 2019 (10 tháng vẫn còn thời hiệu) và thuộc căn cứ sa thải tại Điều 125; trình tự NĐ 145 Điều 70 đều hợp lệ.",
        ),
        _item(
            32,
            category="Q4_multihop",
            actor_role="employer",
            query="Nhân viên Y đi làm thêm 3 giờ vào ban đêm của ngày nghỉ hằng tuần (từ 22h đến 01h sáng hôm sau, trước đó đã làm đủ 8 giờ ban ngày của ngày nghỉ hằng tuần). Tiền lương làm thêm giờ ban đêm được tính theo công thức nào tại Điều 98 BLLĐ và Điều 57 NĐ 145?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art98", "145-2020-ND-CP:v2021:Art57"],
            gold_answer_summary="Theo Điều 98 BLLĐ 2019 (làm thêm ban đêm ngày nghỉ hằng tuần, trước đó có làm việc ban ngày): đơn giá = 200% (ngày nghỉ hằng tuần) + 30% (phụ cấp ban đêm) + 20% × 200% (40%) = 270% tiền lương giờ của công việc đang làm vào ngày làm việc bình thường (hướng dẫn chi tiết tại NĐ 145/2020).",
        ),
        _item(
            33,
            category="Q4_multihop",
            actor_role="employee",
            query="Hôm qua công ty gửi thông báo nghỉ việc nhưng không ghi rõ lý do và cũng chỉ nói miệng sẽ thanh toán lương sau. Tôi muốn biết công ty làm vậy đúng hay sai luật?",
            event_date="2026-05-10",
            is_underspecified=True,
            gold_verdict="CONDITIONAL_NEED_INFO",
            gold_citations=["45-2019-QH14:v2021:Art36", "45-2019-QH14:v2021:Art45", "45-2019-QH14:v2021:Art48"],
            gold_answer_summary="Chưa đủ dữ kiện để kết luận dứt khoát: Cần bổ sung (1) loại HĐLĐ đang ký (hay đang thử việc theo Điều 27); (2) căn cứ chấm dứt theo Điều 34 hay đơn phương Điều 36; (3) thời hạn đã báo trước; (4) có thuộc trường hợp bảo vệ đặc biệt tại Điều 37 không.",
        ),
        _item(
            34,
            category="Q4_multihop",
            actor_role="employee",
            query="Sếp bảo tuần sau em nghỉ đi, phòng mình giải thể rồi. Em ký hợp đồng mấy tháng rồi nhưng cũng chưa rõ có thuộc diện hưởng trợ cấp mất việc không. Em nên kiểm tra thêm thông tin gì?",
            event_date="2026-05-10",
            is_underspecified=True,
            gold_verdict="CONDITIONAL_NEED_INFO",
            gold_citations=["45-2019-QH14:v2021:Art42", "45-2019-QH14:v2021:Art47", "45-2019-QH14:v2021:Art45"],
            gold_answer_summary="Chưa đủ dữ kiện: Cần xác minh rõ (1) tổng thời gian đã làm việc thường xuyên tại công ty (đủ 12 tháng trở lên mới đủ điều kiện trợ cấp mất việc theo Điều 47); (2) loại HĐLĐ và thời hạn báo trước hợp lệ; (3) công ty có lập phương án sử dụng lao động và thông báo bằng văn bản theo Điều 42, 44, 45 hay không.",
        ),
        _item(
            35,
            category="Q4_multihop",
            actor_role="employer",
            query="Công ty có được tự động trừ tiền làm hỏng thiết bị vào lương tháng của nhân viên mà không lập biên bản xác định thiệt hại, hoặc trừ một lần tới 50% tiền lương hằng tháng không?",
            event_date="2026-05-10",
            gold_verdict="ILLEGAL",
            gold_citations=["45-2019-QH14:v2021:Art102", "45-2019-QH14:v2021:Art129"],
            gold_answer_summary="Trái pháp luật: Khoản 3 Điều 102 BLLĐ 2019 giới hạn mức khấu trừ tiền lương hằng tháng tối đa không quá 30% tiền lương thực trả hằng tháng sau khi trích nộp BHXH/BHYT/BHTN và thuế TNCN; mọi xử lý bồi thường phải tuân thủ Điều 129–130.",
        ),
        _item(
            36,
            category="Q4_multihop",
            actor_role="employee",
            query="Trong năm 2026, nhân viên bị tai nạn giao thông trên tuyến đường đi làm về hợp lý bị suy giảm khả năng lao động 15% được cơ quan thẩm quyền kết luận là tai nạn lao động. Người này có được Quỹ TNLĐ-BNN trả trợ cấp một lần không và trách nhiệm công ty ra sao?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["84-2015-QH13:v2016:Art45", "84-2015-QH13:v2016:Art48", "84-2015-QH13:v2016:Art39"],
            gold_answer_summary="Theo Điều 45 và Điều 48 Luật ATVSLĐ 84/2015/QH13, NLĐ suy giảm từ 5% đến 30% được hưởng trợ cấp một lần từ Quỹ TNLĐ-BNN; NSDLĐ có trách nhiệm chi trả trợ cấp TNLĐ tối thiểu tương ứng (Điều 39) và quyền lợi điều trị (Điều 38) theo mức lỗi xác định.",
        ),

        # --- Q5_temporal (7 câu): Hiệu lực văn bản đúng mốc thời gian ---
        _item(
            37,
            category="Q5_temporal",
            actor_role="employee",
            query="Vào tháng 10/2025, một nhân viên đang làm việc tại Vùng I được trả mức lương chính thức 4.800.000 đồng/tháng. Theo Nghị định lương tối thiểu đang có hiệu lực tại tháng 10/2025, mức lương này có hợp pháp không?",
            event_date="2025-10-15",
            gold_verdict="ILLEGAL",
            gold_citations=["74-2024-ND-CP:v2024:Art03", "45-2019-QH14:v2021:Art90"],
            gold_answer_summary="Trái pháp luật: Tại tháng 10/2025, văn bản áp dụng là Nghị định 74/2024/NĐ-CP quy định mức lương tối thiểu Vùng I là 4.960.000 đồng/tháng; mức trả 4.800.000 đồng thấp hơn mức sàn hợp pháp.",
        ),
        _item(
            38,
            category="Q5_temporal",
            actor_role="employee",
            query="Vào tháng 08/2026, chị Mai sinh một con thứ hai (sinh thường tại bệnh viện). Theo quy định hiệu lực tại thời điểm sinh tháng 08/2026, chị Mai được nghỉ thai sản mấy tháng?",
            event_date="2026-08-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2026-07:Art139"],
            gold_answer_summary="Theo khoản 1 Điều 139 Bộ luật Lao động 2019 (được sửa đổi bởi Luật Dân số 113/2025/QH15 có hiệu lực từ 01/07/2026, bản hợp nhất 18/VBHN-VPQH), lao động nữ sinh con thứ hai được nghỉ thai sản 07 tháng.",
        ),
        _item(
            39,
            category="Q5_temporal",
            actor_role="employee",
            query="Vào tháng 03/2026, chị Hà sinh con thứ hai bình thường. Tại thời điểm tháng 03/2026 (trước ngày 01/07/2026), thời gian nghỉ thai sản của chị Hà được áp dụng mấy tháng?",
            event_date="2026-03-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art139"],
            gold_answer_summary="Tại tháng 03/2026, quy định tăng nghỉ thai sản con thứ hai (07 tháng) có hiệu lực từ 01/07/2026 chưa có hiệu lực; áp dụng Điều 139 BLLĐ 2019 bản hiện hành lúc đó nên thời gian nghỉ thai sản là 06 tháng.",
        ),
        _item(
            40,
            category="Q5_temporal",
            actor_role="employee",
            query="Vào tháng 09/2026, anh Bình đóng BHTN 48 tháng với lương bình quân 6 tháng cuối 30.000.000 đồng/tháng ở khu vực Vùng I nộp hồ sơ hưởng BHTN. Trần trợ cấp thất nghiệp tối đa/tháng và ngày bắt đầu hưởng theo Luật Việc làm 74/2025 là bao nhiêu?",
            event_date="2026-09-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["74-2025-QH15:v2026:Art39", "293-2025-ND-CP:v2026:Art03"],
            gold_answer_summary="Theo Điều 39 Luật Việc làm 74/2025/QH15 và NĐ 293/2025/NĐ-CP (hiệu lực từ 01/01/2026): 60% × 30tr = 18tr nhưng chạm trần tối đa 5 × lương tối thiểu Vùng I (5 × 5.310.000 = 26.550.000đ nên giữ nguyên 18.000.000đ; nếu lương cao hơn nữa mới kịch trần 26.550.000đ); thời gian hưởng 4 tháng, bắt đầu hưởng từ ngày làm việc thứ 11.",
        ),
        _item(
            41,
            category="Q5_temporal",
            actor_role="employee",
            query="Tháng 10/2025, người lao động làm việc ở doanh nghiệp tư nhân Vùng I với lương đóng BHTN 50.000.000 đồng/tháng khi hưởng trợ cấp thất nghiệp bị khống chế mức trần tối đa bao nhiêu đồng/tháng và hưởng từ ngày thứ mấy?",
            event_date="2025-10-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["38-2013-QH13:v2015:Art50", "74-2024-ND-CP:v2024:Art03"],
            gold_answer_summary="Tại tháng 10/2025, áp dụng Điều 50 Luật Việc làm 38/2013/QH13 và NĐ 74/2024/NĐ-CP: mức hưởng tối đa không quá 5 lần lương tối thiểu Vùng I = 5 × 4.960.000 = 24.800.000 đồng/tháng; bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.",
        ),
        _item(
            42,
            category="Q5_temporal",
            actor_role="both",
            query="Từ ngày 01/07/2025 trở đi, người lao động đủ tuổi nghỉ hưu nhưng còn thiếu tối đa bao nhiêu tháng đóng BHXH thì được đóng một lần cho thời gian còn thiếu để hưởng lương hưu theo Luật BHXH 2024 và Nghị định 158/2025?",
            event_date="2026-05-10",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["41-2024-QH15:v2025:Art64", "158-2025-ND-CP:v2025:Art12"],
            gold_answer_summary="Theo Điều 64 Luật BHXH 41/2024/QH15 và Điều 12 NĐ 158/2025/NĐ-CP (hiệu lực từ 01/07/2025), điều kiện số năm đóng BHXH tối thiểu hưởng lương hưu giảm còn 15 năm (và hướng dẫn đóng bổ sung nếu còn thiếu theo luật).",
        ),
        _item(
            43,
            category="Q5_temporal",
            actor_role="employer",
            query="Trong năm 2019 (trước khi BLLĐ 2019 có hiệu lực), một người lao động ký hợp đồng xác định thời hạn 12 tháng muốn đơn phương chấm dứt hợp đồng lao động trước hạn không nêu lý do theo Bộ luật Lao động 2012. Việc đơn phương nghỉ không có lý do ở năm 2019 có hợp pháp không?",
            event_date="2019-08-10",
            gold_verdict="ILLEGAL",
            gold_citations=["10-2012-QH13:v2013:Art37"],
            gold_answer_summary="Trái pháp luật tại thời điểm năm 2019: Điều 37 Bộ luật Lao động 10/2012/QH13 (có hiệu lực đến 31/12/2020) yêu cầu NLĐ ký HĐLĐ xác định thời hạn PHẢI có một trong các lý do luật định mới được đơn phương chấm dứt.",
        ),

        # --- Q6_compare (7 câu): So sánh hai mốc thời gian 2015–2026 ---
        _item(
            44,
            category="Q6_compare",
            actor_role="both",
            query="So sánh mức lương tối thiểu tháng Vùng I đến Vùng IV giữa giai đoạn năm 2025 (Nghị định 74/2024/NĐ-CP) và giai đoạn từ 01/01/2026 (Nghị định 293/2025/NĐ-CP)?",
            event_date="2026-05-10",
            comparison_date="2025-10-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["293-2025-ND-CP:v2026:Art03", "74-2024-ND-CP:v2024:Art03"],
            gold_answer_summary="NĐ 293/2025/NĐ-CP (hiệu lực từ 01/01/2026) tăng lương tối thiểu cả 4 vùng so với NĐ 74/2024/NĐ-CP: Vùng I tăng từ 4.960.000 lên 5.310.000đ; Vùng II từ 4.410.000 lên 4.730.000đ; Vùng III từ 3.860.000 lên 4.140.000đ; Vùng IV từ 3.450.000 lên 3.700.000đ.",
        ),
        _item(
            45,
            category="Q6_compare",
            actor_role="employee",
            query="So sánh thời gian chờ hưởng trợ cấp thất nghiệp và cách xác định mức hưởng tối đa giữa tháng 10/2025 (Luật Việc làm 38/2013) và tháng 08/2026 (Luật Việc làm 74/2025)?",
            event_date="2026-08-15",
            comparison_date="2025-10-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["74-2025-QH15:v2026:Art39", "38-2013-QH13:v2015:Art50"],
            gold_answer_summary="So với Điều 50 Luật 38/2013/QH13 (hưởng từ ngày thứ 16, khối nhà nước giới hạn theo lương cơ sở), Điều 39 Luật 74/2025/QH15 rút ngắn thời điểm hưởng xuống ngày làm việc thứ 11 và thống nhất mức trần 05 lần lương tối thiểu tháng theo vùng.",
        ),
        _item(
            46,
            category="Q6_compare",
            actor_role="employee",
            query="So sánh thời gian nghỉ thai sản khi sinh con thứ hai giữa tháng 04/2026 và tháng 08/2026 theo tiến trình sửa đổi Điều 139 Bộ luật Lao động 2019?",
            event_date="2026-08-15",
            comparison_date="2026-04-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2026-07:Art139", "45-2019-QH14:v2021:Art139"],
            gold_answer_summary="Trước 01/07/2026 (bản v2021), lao động nữ sinh con được nghỉ 06 tháng (tăng 01 tháng mỗi con từ con thứ hai chỉ khi sinh đôi trở lên). Từ 01/07/2026 (bản v2026-07 hợp nhất Luật Dân số 113/2025), lao động nữ sinh con thứ hai được nghỉ thai sản 07 tháng.",
        ),
        _item(
            47,
            category="Q6_compare",
            actor_role="employee",
            query="So sánh quyền đơn phương chấm dứt hợp đồng lao động xác định thời hạn của người lao động giữa năm 2019 (BLLĐ 2012) và năm 2026 (BLLĐ 2019)?",
            event_date="2026-05-10",
            comparison_date="2019-06-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art35", "10-2012-QH13:v2013:Art37"],
            gold_answer_summary="Năm 2019 theo Điều 37 BLLĐ 2012, NLĐ HĐ xác định thời hạn phải có lý do chính đáng luật định mới được đơn phương nghỉ; sang Điều 35 BLLĐ 2019, NLĐ chỉ cần báo trước đúng thời hạn (30 ngày với HĐ 12–36 tháng, 3 ngày làm việc <12 tháng) mà không cần nêu lý do.",
        ),
        _item(
            48,
            category="Q6_compare",
            actor_role="employee",
            query="So sánh điều kiện số năm đóng BHXH tối thiểu để hưởng lương hưu giữa giai đoạn năm 2024 (trước Luật BHXH 2024) và năm 2026 (Luật BHXH 41/2024/QH15)?",
            event_date="2026-05-10",
            comparison_date="2024-10-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["41-2024-QH15:v2025:Art64", "45-2019-QH14:v2021:Art169"],
            gold_answer_summary="Từ ngày 01/07/2025, Điều 64 Luật BHXH 41/2024/QH15 giảm điều kiện số năm đóng BHXH bắt buộc tối thiểu từ đủ 20 năm xuống còn đủ 15 năm để NLĐ đủ tuổi nghỉ hưu theo Điều 169 BLLĐ 2019 được hưởng lương hưu hằng tháng.",
        ),
        _item(
            49,
            category="Q6_compare",
            actor_role="both",
            query="So sánh khung điều chỉnh thời giờ làm thêm tối đa theo tháng và ngành nghề được làm thêm đến 300 giờ/năm giữa năm 2019 (BLLĐ 2012) và năm 2026 (BLLĐ 2019)?",
            event_date="2026-05-10",
            comparison_date="2019-08-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["45-2019-QH14:v2021:Art107", "10-2012-QH13:v2013:Art106"],
            gold_answer_summary="Điều 106 BLLĐ 2012 giới hạn làm thêm tối đa 30 giờ/tháng; sang Điều 107 BLLĐ 2019 nâng trần làm thêm giờ lên 40 giờ/tháng và mở rộng các nhóm trường hợp được tổ chức làm thêm không quá 300 giờ/năm.",
        ),
        _item(
            50,
            category="Q6_compare",
            actor_role="both",
            query="So sánh khung điều chỉnh giao kết hợp đồng lao động điện tử giữa giai đoạn năm 2024 (khi chưa có Nghị định riêng) và từ 01/01/2026 (có Nghị định 337/2025/NĐ-CP)?",
            event_date="2026-05-10",
            comparison_date="2024-10-15",
            gold_verdict="FACTUAL_EXPLANATION",
            gold_citations=["337-2025-ND-CP:v2026:Art06", "45-2019-QH14:v2021:Art14"],
            gold_answer_summary="Năm 2024 mới ghi nhận nguyên tắc HĐLĐ qua phương tiện điện tử tại Điều 14 BLLĐ 2019; từ 01/01/2026, Nghị định 337/2025/NĐ-CP quy định đầy đủ điều kiện kỹ thuật, phương thức giao kết, Nền tảng HĐLĐ điện tử và chuyển đổi hợp đồng điện tử/giấy.",
        ),
    ]


def main() -> int:
    items = build_ood_50_items()
    assert len(items) == 50, f"Expected 50 OOD items, got {len(items)}"

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        "\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n",
        encoding="utf-8",
    )

    # 1. Schema validation
    cnt, errs = validate_jsonl(OUT_PATH, SCHEMA_MAP["benchmark"])
    if errs:
        print("[FAIL] Schema validation errors in ood_50.jsonl:", errs[:10])
        return 1

    # 2. Citation + Temporal audit against full Corpus v2
    unit_map = load_legal_units()
    audit_errs = audit_items(items, unit_map, check_quotas=False)
    if audit_errs:
        print("[FAIL] Audit errors in ood_50.jsonl:", audit_errs[:10])
        return 1

    # 3. Anti-leakage check against dev.jsonl and test.jsonl
    old_items = [
        json.loads(ln)
        for p in (DEV_PATH, TEST_PATH)
        for ln in p.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    old_ids = {x["id"] for x in old_items}
    old_qs = {" ".join(x["query"].lower().split()) for x in old_items}
    new_ids = {x["id"] for x in items}
    new_qs = {" ".join(x["query"].lower().split()) for x in items}
    assert old_ids.isdisjoint(new_ids), "OOD IDs collide with dev/test!"
    assert old_qs.isdisjoint(new_qs), "OOD queries collide with dev/test!"

    cats = Counter(x["category"] for x in items)
    verdicts = Counter(x["gold_verdict"] for x in items)
    print(f"[OK] Đã tạo & kiểm định 100% OOD-50 ({cnt} câu, 0 lỗi) -> {OUT_PATH}")
    print(f"     Categories: {dict(cats)}")
    print(f"     Verdicts:   {dict(verdicts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
