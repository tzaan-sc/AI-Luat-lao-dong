import type { BenchmarkResultsResponse } from '../types'

interface ResearchBenchmarksProps {
  bench: BenchmarkResultsResponse | null
  compareNaive: boolean
  onToggleCompareNaive: (v: boolean) => void
  useLlm: boolean
  onToggleUseLlm: (v: boolean) => void
}

function pct(val: string | undefined): string {
  const n = Number(val)
  return Number.isFinite(n) ? `${(n * 100).toFixed(1)}%` : '—'
}

export function ResearchBenchmarks({
  bench,
  compareNaive,
  onToggleCompareNaive,
  useLlm,
  onToggleUseLlm,
}: ResearchBenchmarksProps) {
  const chunkRows = (bench?.chunking_table || []).filter(
    (r) => r.mode === 'hybrid_temporal_rerank_test',
  )

  return (
    <div className="research-shell">
      <div className="research-header">
        <div>
          <h2 className="page-title">Minh bạch Kiểm định & Kết quả Thực nghiệm (CT-LegalRAG)</h2>
          <p className="page-sub">
            Đánh giá công bằng trên bộ chuẩn VN-LaborTermination-CTBench-2026 (test.jsonl, N = 150) với cùng LLM Qwen3-4B.
          </p>
        </div>

        <div className="settings-card">
          <label className="switch-row">
            <input
              type="checkbox"
              checked={compareNaive}
              onChange={(e) => onToggleCompareNaive(e.target.checked)}
            />
            <span>Hiển thị hộp đối chứng M1 Naive RAG trong khung trò chuyện (phục vụ trình bày học thuật)</span>
          </label>
          <label className="switch-row">
            <input
              type="checkbox"
              checked={useLlm}
              onChange={(e) => onToggleUseLlm(e.target.checked)}
            />
            <span>Tự động gọi LLM Qwen3-4B trực tuyến khi cấu hình `.env` đang bật</span>
          </label>
        </div>
      </div>

      <section className="table-card">
        <h3>1. Bảng đối chứng tổng thể M1 → M5 (test.jsonl, N = 150)</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Hệ thống</th>
                <th>Recall@5</th>
                <th>Recall@10</th>
                <th>MRR</th>
                <th>Temporal Acc</th>
                <th>Citation F1</th>
                <th>Halluc. Cit ↓</th>
                <th>Cond. Cov</th>
                <th>Exc. Cov</th>
                <th>Answer Acc</th>
                <th>Faithful</th>
              </tr>
            </thead>
            <tbody>
              {(bench?.main_table || []).map((r) => (
                <tr key={r.system} className={r.system === 'M5_ct_legalrag' ? 'highlight' : ''}>
                  <td>{r.system}</td>
                  <td>{pct(r['recall@5'])}</td>
                  <td>{pct(r['recall@10'])}</td>
                  <td>{Number(r.mrr || 0).toFixed(3)}</td>
                  <td>{pct(r.temporal_accuracy)}</td>
                  <td>{pct(r.citation_f1)}</td>
                  <td>{pct(r.hallucinated_citation_rate)}</td>
                  <td>{pct(r.condition_coverage)}</td>
                  <td>{pct(r.exception_coverage)}</td>
                  <td>{pct(r.answer_accuracy)}</td>
                  <td>{pct(r.faithfulness)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="table-card">
        <h3>2. Nghiên cứu cắt bỏ — Ablation Study (6 biến thể)</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Biến thể</th>
                <th>Recall@5</th>
                <th>Temporal Acc</th>
                <th>Citation F1</th>
                <th>Cond. Cov</th>
                <th>Exc. Cov</th>
                <th>Answer Acc</th>
                <th>Faithful</th>
              </tr>
            </thead>
            <tbody>
              {(bench?.ablation_table || []).map((r) => (
                <tr key={r.system} className={r.system === 'M5_ct_legalrag' ? 'highlight' : ''}>
                  <td>{r.system}</td>
                  <td>{pct(r['recall@5'])}</td>
                  <td>{pct(r.temporal_accuracy)}</td>
                  <td>{pct(r.citation_f1)}</td>
                  <td>{pct(r.condition_coverage)}</td>
                  <td>{pct(r.exception_coverage)}</td>
                  <td>{pct(r.answer_accuracy)}</td>
                  <td>{pct(r.faithfulness)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {chunkRows.length > 0 && (
        <section className="table-card">
          <h3>3. Đánh giá 4 Chiến lược Chunking (Kaggle GPU: BGE-M3 + BM25 + BGE-Reranker)</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Chiến lược Chunk</th>
                  <th>Số chunks</th>
                  <th>Toàn vẹn biên</th>
                  <th>Độ dài Top-5 (ký tự)</th>
                  <th>Article R@5</th>
                  <th>Exact Clause/Point R@5</th>
                  <th>Temporal Acc</th>
                </tr>
              </thead>
              <tbody>
                {chunkRows.map((r) => (
                  <tr key={r.strategy} className={r.strategy === 'C4_hierarchical_ct' ? 'highlight' : ''}>
                    <td>{r.strategy}</td>
                    <td>{r.num_chunks}</td>
                    <td>{pct(r.boundary_integrity)}</td>
                    <td>{Number(r.avg_top5_context_chars).toLocaleString('vi-VN')}</td>
                    <td>{pct(r['article_recall@5'])}</td>
                    <td>{pct(r['exact_unit_recall@5'])}</td>
                    <td>{pct(r.temporal_accuracy)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}
