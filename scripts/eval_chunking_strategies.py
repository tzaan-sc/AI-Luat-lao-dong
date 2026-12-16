"""Đánh giá định lượng & so sánh 4 chiến lược Chunking pháp luật trên Kaggle GPU (BGE-M3 + BM25 + BGE-Reranker-v2-m3).

4 Chiến lược đối chứng trên cùng 7 văn bản pháp luật (728 Điều phiên bản hóa):
  1. C1_fixed_512      : Cắt cố định 512 ký tự, overlap 64 ký tự (chuẩn RAG phổ thông)
  2. C2_fixed_1024     : Cắt cố định 1024 ký tự, overlap 128 ký tự (cửa sổ rộng)
  3. C3_article_only   : Cắt thô theo cấp Điều (728 chunks, không tách Khoản/Điểm)
  4. C4_hierarchical_ct: Cắt phân cấp Điều -> Khoản -> Điểm + context_header (3,976 chunks — CT-LegalRAG)

Đánh giá công bằng trên cả `dev.jsonl` (50) và `test.jsonl` (150) với 2 chế độ:
  - Dense-only (`BAAI/bge-m3`)
  - Hybrid + Temporal + Rerank (`BGE-M3` + `Legal BM25` + `Temporal Filter` + `BGE-Reranker-v2-m3`)
Kèm kiểm định Paired Bootstrap (`n=10,000, alpha=0.05`).
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi

from ct_legalrag.evaluation.metrics import _hierarchical_match
from ct_legalrag.evaluation.stats import paired_bootstrap_test
from ct_legalrag.indexing.build_bm25 import date_to_int, tokenize_legal_vi
from ct_legalrag.reasoning.query_understanding import QueryUnderstandingModule

PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
BENCH_DIR = PROJECT_ROOT / "data" / "benchmark"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def article_uid_of(unit_id: str) -> str:
    """Rút gọn `DOC:VER:ArtXX:ClY:Ptz` -> `DOC:VER:ArtXX` để so khớp công bằng ở mức Điều + Phiên bản."""
    parts = unit_id.split(":")
    return ":".join(parts[:3]) if len(parts) >= 3 else unit_id


def build_article_records(units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tạo đúng 728 bản ghi cấp Điều đầy đủ (ghép thêm Khoản nếu bản ghi Điều chỉ chứa tiêu đề)."""
    by_art: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for u in units:
        by_art[(u["doc_code"], u["version_tag"], str(u["article_number"]))].append(u)

    articles: list[dict[str, Any]] = []
    for key in sorted(by_art.keys()):
        grp = by_art[key]
        art_row = next(u for u in grp if u["hierarchy_level"] == "Article")
        clauses = [u for u in grp if u["hierarchy_level"] == "Clause"]
        full_text = art_row["text"].strip()
        if clauses:
            clauses_joined = "\n".join(c["text"].strip() for c in clauses)
            if len(full_text) < len(clauses_joined) * 0.85:
                full_text = f"{full_text}\n{clauses_joined}".strip()
        rec = dict(art_row)
        rec["text"] = full_text
        rec["covered_article_ids"] = [article_uid_of(art_row["unit_id"])]
        rec["covered_unit_ids"] = [u["unit_id"] for u in grp]
        rec["is_boundary_intact"] = True
        rec["chunk_id"] = art_row["unit_id"]
        articles.append(rec)
    return articles


def build_fixed_chunks(
    articles: list[dict[str, Any]],
    *,
    chunk_size: int,
    overlap: int,
) -> list[dict[str, Any]]:
    """Cắt trượt cố định trên chuỗi văn bản liên tục theo từng `(doc_code, version_tag)`."""
    by_doc_ver: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for a in articles:
        by_doc_ver[(a["doc_code"], a["version_tag"])].append(a)

    chunks: list[dict[str, Any]] = []
    step = max(1, chunk_size - overlap)

    for (doc_code, ver_tag), doc_arts in sorted(by_doc_ver.items()):
        # Nối toàn văn các Điều thuộc cùng (doc_code, version_tag) kèm bảng tọa độ từng Điều
        stream_parts: list[str] = []
        spans: list[tuple[int, int, dict[str, Any]]] = []
        cursor = 0
        for a in doc_arts:
            block = f"{a.get('context_header') or ''}\n{a['text']}".strip()
            start = cursor
            end = cursor + len(block)
            spans.append((start, end, a))
            stream_parts.append(block)
            cursor = end + 2  # "\n\n"
        full_stream = "\n\n".join(stream_parts)

        idx = 0
        pos = 0
        while pos < len(full_stream):
            end_pos = min(len(full_stream), pos + chunk_size)
            text_slice = full_stream[pos:end_pos].strip()
            if text_slice:
                touched = [a for s, e, a in spans if not (end_pos <= s or pos >= e)]
                if not touched:
                    touched = [spans[-1][2]]
                # Boundary intact chỉ đúng khi chunk nằm trọn trong 1 Điều và khớp biên đầu-cuối câu/Điều
                intact = len(touched) == 1 and any(
                    pos == s and end_pos >= e for s, e, _ in spans if not (end_pos <= s or pos >= e)
                )
                eff_from = min(a["effective_from"] for a in touched)
                eff_to_vals = [a["effective_to"] for a in touched]
                eff_to = None if any(v is None for v in eff_to_vals) else max(eff_to_vals)
                chunks.append(
                    {
                        "chunk_id": f"{doc_code}:{ver_tag}:Fixed{chunk_size}_{idx:04d}",
                        "unit_id": f"{doc_code}:{ver_tag}:Fixed{chunk_size}_{idx:04d}",
                        "doc_code": doc_code,
                        "version_tag": ver_tag,
                        "effective_from": eff_from,
                        "effective_to": eff_to,
                        "context_header": "",
                        "text": text_slice,
                        "covered_article_ids": list(dict.fromkeys(article_uid_of(a["unit_id"]) for a in touched)),
                        "covered_unit_ids": [],
                        "is_boundary_intact": intact,
                    }
                )
                idx += 1
            if end_pos >= len(full_stream):
                break
            pos += step
    return chunks


def build_hierarchical_chunks(units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Chiến lược đề xuất CT-LegalRAG: 3,976 đơn vị phân cấp Điều -> Khoản -> Điểm + context_header."""
    out: list[dict[str, Any]] = []
    for u in units:
        rec = dict(u)
        rec["chunk_id"] = u["unit_id"]
        rec["covered_article_ids"] = [article_uid_of(u["unit_id"])]
        rec["covered_unit_ids"] = [u["unit_id"]]
        rec["is_boundary_intact"] = True
        out.append(rec)
    return out


class GenericChunkBM25:
    def __init__(self, chunks: list[dict[str, Any]]) -> None:
        self.chunks = chunks
        self.eff_from = np.array([date_to_int(c["effective_from"], 0) for c in chunks], dtype=np.int32)
        self.eff_to = np.array([date_to_int(c["effective_to"], 99991231) for c in chunks], dtype=np.int32)
        corpus = [
            tokenize_legal_vi(f"{c.get('context_header') or ''} {c['text']}")
            for c in chunks
        ]
        self.bm25 = BM25Okapi(corpus)

    def search(self, query: str, top_k: int = 20, event_date: str | None = None) -> list[int]:
        q_toks = tokenize_legal_vi(query)
        scores = np.asarray(self.bm25.get_scores(q_toks), dtype=np.float32)
        if event_date is not None:
            t_int = date_to_int(event_date)
            scores = np.where((self.eff_from <= t_int) & (self.eff_to >= t_int), scores, -1e9)
        k = min(top_k, len(self.chunks))
        top_idx = np.argpartition(scores, -k)[-k:]
        top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]
        return [int(i) for i in top_idx if scores[i] > -1e8]


def rrf_merge(lists: list[list[int]], k: int = 60, top_n: int = 20) -> list[int]:
    scores: dict[int, float] = {}
    for lst in lists:
        for rank, idx in enumerate(lst, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(scores.keys(), key=lambda i: scores[i], reverse=True)[:top_n]


def evaluate_chunk_rankings(
    strategy_name: str,
    chunks: list[dict[str, Any]],
    items: list[dict[str, Any]],
    rankings: list[list[int]],
) -> dict[str, Any]:
    """Chấm 6 chỉ số đánh giá chunk công bằng cho 1 tập kết quả truy xuất."""
    art_r5, art_r10, art_mrr = [], [], []
    exact_r5, temp_accs, ctx_lens = [], [], []

    for it, ranked_idx in zip(items, rankings):
        gold_cits = it["gold_citations"]
        gold_arts = list(dict.fromkeys(article_uid_of(g) for g in gold_cits))
        top5 = [chunks[i] for i in ranked_idx[:5]]
        top10 = [chunks[i] for i in ranked_idx[:10]]

        # 1. Article+Version Recall@5 & Recall@10 (100% công bằng cho cả Fixed-size, Article-only, Hierarchical)
        hit5 = sum(1 for ga in gold_arts if any(ga in c["covered_article_ids"] for c in top5))
        hit10 = sum(1 for ga in gold_arts if any(ga in c["covered_article_ids"] for c in top10))
        art_r5.append(hit5 / max(1, len(gold_arts)))
        art_r10.append(hit10 / max(1, len(gold_arts)))

        # 2. Article+Version MRR
        rr = 0.0
        for rank, c in enumerate(top10, start=1):
            if any(ga in c["covered_article_ids"] for ga in gold_arts):
                rr = 1.0 / rank
                break
        art_mrr.append(rr)

        # 3. Exact Clause/Point Pinpoint Recall@5 (chỉ tính trúng khi chunk định vị ĐÚNG cấp Điều/Khoản/Điểm
        #    — Fixed-size không có unit_id chính xác; Article-only chỉ khớp khi gold là cấp Điều hoặc trùng nguyên Điều)
        if strategy_name.startswith("C1_") or strategy_name.startswith("C2_"):
            exact_hits = 0
        elif strategy_name.startswith("C3_"):
            # Cấp Điều chỉ định vị chính xác được các trích dẫn cấp Điều (không tách được Khoản/Điểm riêng)
            exact_hits = sum(
                1 for g in gold_cits if g.count(":") == 2 and any(c["unit_id"] == g for c in top5)
            )
        else:
            exact_hits = sum(
                1 for g in gold_cits if any(_hierarchical_match(c["unit_id"], g) for c in top5)
            )
        exact_r5.append(exact_hits / max(1, len(gold_cits)))

        # 4. Temporal Accuracy trên top-5
        ev_date = it["event_date"]
        cmp_date = it.get("comparison_date")
        is_cmp = it["category"] == "Q6_compare" and bool(cmp_date)
        valid_c = 0
        cov_ev = cov_cmp = False
        for c in top5:
            ok_ev = c["effective_from"] <= ev_date and (c["effective_to"] is None or c["effective_to"] >= ev_date)
            ok_cmp = (
                c["effective_from"] <= cmp_date and (c["effective_to"] is None or c["effective_to"] >= cmp_date)
                if (is_cmp and cmp_date)
                else False
            )
            cov_ev = cov_ev or ok_ev
            cov_cmp = cov_cmp or ok_cmp
            if ok_ev or ok_cmp:
                valid_c += 1
        t_acc = valid_c / max(1, len(top5))
        if is_cmp and not (cov_ev and cov_cmp):
            t_acc *= 0.5
        temp_accs.append(t_acc)

        # 5. Context footprint (tổng ký tự top-5 đưa vào LLM)
        ctx_lens.append(sum(len(c["text"]) for c in top5))

    lengths = sorted(len(c["text"]) for c in chunks)
    boundary_pct = sum(1 for c in chunks if c["is_boundary_intact"]) / max(1, len(chunks))

    return {
        "strategy": strategy_name,
        "num_chunks": len(chunks),
        "median_chars": int(lengths[len(lengths) // 2]),
        "p95_chars": int(lengths[int(len(lengths) * 0.95)]),
        "boundary_integrity": round(boundary_pct, 4),
        "avg_top5_context_chars": round(float(np.mean(ctx_lens)), 1),
        "article_recall@5": round(float(np.mean(art_r5)), 4),
        "article_recall@10": round(float(np.mean(art_r10)), 4),
        "article_mrr": round(float(np.mean(art_mrr)), 4),
        "exact_unit_recall@5": round(float(np.mean(exact_r5)), 4),
        "temporal_accuracy": round(float(np.mean(temp_accs)), 4),
        "per_item": {
            "article_recall@5": art_r5,
            "article_recall@10": art_r10,
            "article_mrr": art_mrr,
            "exact_unit_recall@5": exact_r5,
            "temporal_accuracy": temp_accs,
        },
    }


def run_experiment(
    *,
    device: str = "cuda",
    out_dir: Path = PROJECT_ROOT / "experiments" / "results",
    bm25_only_smoke: bool = False,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    units = load_jsonl(UNITS_PATH)
    articles = build_article_records(units)
    dev_items = load_jsonl(BENCH_DIR / "dev.jsonl")
    test_items = load_jsonl(BENCH_DIR / "test.jsonl")
    all_items = dev_items + test_items

    strategies = {
        "C1_fixed_512": build_fixed_chunks(articles, chunk_size=512, overlap=64),
        "C2_fixed_1024": build_fixed_chunks(articles, chunk_size=1024, overlap=128),
        "C3_article_only": articles,
        "C4_hierarchical_ct": build_hierarchical_chunks(units),
    }
    for name, chs in strategies.items():
        b_ok = sum(1 for c in chs if c["is_boundary_intact"]) / len(chs) * 100
        print(f"[INFO] {name:20s}: {len(chs):4d} chunks | boundary_integrity={b_ok:5.1f}%", flush=True)

    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    analyses = [qu.analyze(it["query"]) for it in all_items]

    embedder = None
    reranker = None
    q_vecs = None
    if not bm25_only_smoke:
        import torch
        from sentence_transformers import CrossEncoder, SentenceTransformer

        embedder = SentenceTransformer(
            "BAAI/bge-m3",
            device=device,
            model_kwargs={"dtype": torch.float16} if device.startswith("cuda") else None,
        )
        embedder.max_seq_length = 1024
        q_vecs = np.asarray(
            embedder.encode([it["query"] for it in all_items], batch_size=64, normalize_embeddings=True, show_progress_bar=False),
            dtype=np.float32,
        )

    # Embed all 4 chunk corpora first, then free BGE-M3 before loading BGE-Reranker-v2-m3
    chunk_vecs_by_strat: dict[str, np.ndarray] = {}
    if embedder is not None:
        for name, chs in strategies.items():
            ts = time.perf_counter()
            texts = [f"{c.get('context_header') or ''}\n{c['text']}".strip() for c in chs]
            chunk_vecs_by_strat[name] = np.asarray(
                embedder.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False),
                dtype=np.float32,
            )
            print(f"[OK] BGE-M3 embedded {name} ({len(chs)} chunks) in {time.perf_counter()-ts:.1f}s", flush=True)
        del embedder
        gc.collect()
        if device.startswith("cuda"):
            import torch
            torch.cuda.empty_cache()

        from sentence_transformers import CrossEncoder
        import torch

        reranker = CrossEncoder(
            "BAAI/bge-reranker-v2-m3",
            device=device,
            max_length=1024,
            model_kwargs={"dtype": torch.float16} if device.startswith("cuda") else None,
        )

    all_results: dict[str, dict[str, Any]] = {"dense_only_test": {}, "hybrid_temporal_rerank_test": {}, "hybrid_temporal_rerank_dev": {}}

    for name, chs in strategies.items():
        ts = time.perf_counter()
        bm25 = GenericChunkBM25(chs)
        eff_from = bm25.eff_from
        eff_to = bm25.eff_to
        c_vecs = chunk_vecs_by_strat.get(name)

        def _dense(qv: np.ndarray, top_k: int = 20, event_date: str | None = None) -> list[int]:
            assert c_vecs is not None
            sc = c_vecs @ qv
            if event_date is not None:
                t_int = date_to_int(event_date)
                sc = np.where((eff_from <= t_int) & (eff_to >= t_int), sc, -1e9)
            k = min(top_k, len(chs))
            idx = np.argpartition(sc, -k)[-k:]
            idx = idx[np.argsort(sc[idx])[::-1]]
            return [int(i) for i in idx if sc[i] > -1e8]

        # 1. Dense-only (không lọc thời gian, đánh giá thuần năng lực vector hóa của chunk)
        dense_rankings_all: list[list[int]] = []
        # 2. Hybrid + Temporal + Rerank (công bằng với quy trình truy xuất thật)
        hybrid_cands_all: list[tuple[list[int], list[int] | None]] = []
        unique_rerank_pairs: set[tuple[int, int]] = set()

        for q_idx, (it, an) in enumerate(zip(all_items, analyses)):
            if c_vecs is not None and q_vecs is not None:
                dense_rankings_all.append(_dense(q_vecs[q_idx], top_k=10, event_date=None))
            else:
                dense_rankings_all.append(bm25.search(it["query"], top_k=10, event_date=None))

            def _slice_cands(dt: str) -> list[int]:
                b_hits = bm25.search(it["query"], top_k=20, event_date=dt)
                if c_vecs is not None and q_vecs is not None:
                    d_hits = _dense(q_vecs[q_idx], top_k=20, event_date=dt)
                    return rrf_merge([d_hits, b_hits], k=60, top_n=20)
                return b_hits[:20]

            if an.comparison_date:
                c_new = _slice_cands(an.event_date)
                c_old = _slice_cands(an.comparison_date)
                hybrid_cands_all.append((c_new, c_old))
                for ci in c_new + c_old:
                    unique_rerank_pairs.add((q_idx, ci))
            else:
                c_one = _slice_cands(an.event_date)
                hybrid_cands_all.append((c_one, None))
                for ci in c_one:
                    unique_rerank_pairs.add((q_idx, ci))

        score_map: dict[tuple[int, int], float] = {}
        if reranker is not None and unique_rerank_pairs:
            pairs_list = sorted(unique_rerank_pairs)
            pair_texts = [
                (all_items[qi]["query"], f"{chs[ci].get('context_header') or ''}\n{chs[ci]['text']}".strip()[:2400])
                for qi, ci in pairs_list
            ]
            r_scores = reranker.predict(pair_texts, batch_size=64, show_progress_bar=False)
            score_map = {(qi, ci): float(s) for (qi, ci), s in zip(pairs_list, r_scores)}

        hybrid_rankings_all: list[list[int]] = []
        for q_idx, (c_new, c_old) in enumerate(hybrid_cands_all):
            if reranker is not None:
                r_new = sorted(c_new, key=lambda ci: score_map.get((q_idx, ci), -1e9), reverse=True)
                if c_old is not None:
                    r_old = sorted(c_old, key=lambda ci: score_map.get((q_idx, ci), -1e9), reverse=True)
                    merged: list[int] = []
                    seen: set[int] = set()
                    for i in range(max(len(r_new), len(r_old))):
                        for src in (r_new, r_old):
                            if i < len(src) and src[i] not in seen:
                                merged.append(src[i])
                                seen.add(src[i])
                                if len(merged) >= 10:
                                    break
                        if len(merged) >= 10:
                            break
                    hybrid_rankings_all.append(merged)
                else:
                    hybrid_rankings_all.append(r_new[:10])
            else:
                hybrid_rankings_all.append((c_new[:5] + c_old[:5]) if c_old else c_new[:10])

        n_dev = len(dev_items)
        all_results["dense_only_test"][name] = evaluate_chunk_rankings(
            name, chs, test_items, dense_rankings_all[n_dev:]
        )
        all_results["hybrid_temporal_rerank_test"][name] = evaluate_chunk_rankings(
            name, chs, test_items, hybrid_rankings_all[n_dev:]
        )
        all_results["hybrid_temporal_rerank_dev"][name] = evaluate_chunk_rankings(
            name, chs, dev_items, hybrid_rankings_all[:n_dev]
        )
        ht = all_results["hybrid_temporal_rerank_test"][name]
        print(
            f"[OK] {name:20s} ({time.perf_counter()-ts:.1f}s) | Art-R@5={ht['article_recall@5']*100:5.1f}% | "
            f"Exact-R@5={ht['exact_unit_recall@5']*100:5.1f}% | MRR={ht['article_mrr']:.3f} | "
            f"Temp={ht['temporal_accuracy']*100:5.1f}% | Top5Chars={ht['avg_top5_context_chars']:.0f}",
            flush=True,
        )

    # Paired Bootstrap (n=10,000) so sánh C4_hierarchical_ct với 3 chiến lược còn lại trên test.jsonl
    bootstrap_tests: dict[str, Any] = {}
    for mode_key in ("dense_only_test", "hybrid_temporal_rerank_test"):
        c4 = all_results[mode_key]["C4_hierarchical_ct"]["per_item"]
        bootstrap_tests[mode_key] = {}
        for other in ("C1_fixed_512", "C2_fixed_1024", "C3_article_only"):
            ot = all_results[mode_key][other]["per_item"]
            bootstrap_tests[mode_key][f"C4_vs_{other}"] = {
                m: paired_bootstrap_test(c4[m], ot[m], n_resamples=10_000, seed=42)
                for m in ("article_recall@5", "article_recall@10", "article_mrr", "exact_unit_recall@5", "temporal_accuracy")
            }

    # Lọc bỏ mảng per_item trước khi lưu JSON gọn nhẹ
    clean_summary: dict[str, Any] = {
        "execution_sec": round(time.perf_counter() - t0, 1),
        "device": device,
        "bm25_only_smoke": bm25_only_smoke,
        "modes": {
            mk: {
                sname: {k: v for k, v in sdata.items() if k != "per_item"}
                for sname, sdata in mdict.items()
            }
            for mk, mdict in all_results.items()
        },
        "paired_bootstrap": bootstrap_tests,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "chunking_eval_results.json").write_text(
        json.dumps(clean_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    with (out_dir / "chunking_eval_table.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "mode",
                "strategy",
                "num_chunks",
                "median_chars",
                "p95_chars",
                "boundary_integrity",
                "avg_top5_context_chars",
                "article_recall@5",
                "article_recall@10",
                "article_mrr",
                "exact_unit_recall@5",
                "temporal_accuracy",
            ]
        )
        for mk in ("dense_only_test", "hybrid_temporal_rerank_test", "hybrid_temporal_rerank_dev"):
            for sname, r in clean_summary["modes"][mk].items():
                writer.writerow(
                    [
                        mk,
                        sname,
                        r["num_chunks"],
                        r["median_chars"],
                        r["p95_chars"],
                        r["boundary_integrity"],
                        r["avg_top5_context_chars"],
                        r["article_recall@5"],
                        r["article_recall@10"],
                        r["article_mrr"],
                        r["exact_unit_recall@5"],
                        r["temporal_accuracy"],
                    ]
                )

    print(f"[OK] Saved chunking_eval_results.json & chunking_eval_table.csv in {out_dir}", flush=True)
    return clean_summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate 4 legal chunking strategies on GPU/CPU")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "experiments" / "results")
    parser.add_argument("--smoke-bm25", action="store_true")
    args = parser.parse_args()
    run_experiment(device=args.device, out_dir=args.out_dir, bm25_only_smoke=args.smoke_bm25)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
