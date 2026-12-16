import { useEffect, useState } from 'react'
import { api } from './api'
import type {
  ArticleDetailResponse,
  BenchmarkResultsResponse,
  DemoScenarioItem,
  HealthResponse,
  QueryResponse,
} from './types'

const STATUS_LABEL_VI: Record<string, string> = {
  SATISFIED: 'Thỏa mãn',
  VIOLATED: 'Vi phạm',
  MISSING_INFO: 'Thiếu dữ kiện',
  NOT_APPLICABLE: 'Không áp dụng',
  TRIGGERED_VIOLATED: 'Vi phạm ngoại lệ cấm',
  TRIGGERED_WAIVED: 'Được miễn báo trước',
}

function pct(val: string | undefined): string {
  const n = Number(val)
  return Number.isFinite(n) ? `${(n * 100).toFixed(1)}%` : '—'
}

export function App() {
  const [tab, setTab] = useState<'demo' | 'results'>('demo')
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [scenarios, setScenarios] = useState<DemoScenarioItem[]>([])
  const [bench, setBench] = useState<BenchmarkResultsResponse | null>(null)

  const [queryText, setQueryText] = useState('')
  const [actorRole, setActorRole] = useState<'auto' | 'employee' | 'employer' | 'both'>('auto')
  const [eventDate, setEventDate] = useState('2026-05-10')
  const [compareNaive, setCompareNaive] = useState(true)
  const [useLlm, setUseLlm] = useState(true)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<QueryResponse | null>(null)
  const [activeArticle, setActiveArticle] = useState<ArticleDetailResponse | null>(null)

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth(null))
    api.demoScenarios().then((items) => {
      setScenarios(items)
      if (items.length > 0 && !queryText) {
        setQueryText(items[0].query)
        setActorRole(items[0].actor_role)
        setEventDate(items[0].event_date)
      }
    }).catch(() => {})
    api.benchmarkResults().then(setBench).catch(() => {})
  }, [])

  async function handleRun(override?: { query: string; actor_role: string; event_date: string }) {
    const q = (override?.query ?? queryText).trim()
    if (!q) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.query({
        query: q,
        actor_role: override?.actor_role ?? actorRole,
        event_date: (override?.event_date ?? eventDate) || null,
        compare_naive: compareNaive,
        use_llm: useLlm,
      })
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Không kết nối được FastAPI backend (:8000).')
    } finally {
      setLoading(false)
    }
  }

  async function openArticle(unitId: string) {
    try {
      const detail = await api.article(unitId)
      setActiveArticle(detail)
    } catch {
      /* bỏ qua nếu unit không tồn tại */
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1>CT-LegalRAG — Hệ thống Hỏi đáp & Kiểm chứng Pháp luật Lao động Việt Nam</h1>
          <p>
            Condition-aware Temporal Legal RAG • Phạm vi: Chấm dứt Hợp đồng Lao động (Cập nhật mốc 2026)
          </p>
        </div>
        <div className="health-row">
          {health ? (
            <>
              <span className="pill pill-ok">Corpus: {health.corpus_units} điều khoản</span>
              {Object.entries(health.services).map(([k, v]) => (
                <span key={k} className={`pill ${v.status === 'ok' ? 'pill-ok' : 'pill-warn'}`}>
                  {k.toUpperCase()}: {v.status}
                </span>
              ))}
            </>
          ) : (
            <span className="pill pill-warn">Đang kiểm tra Backend (:8000)...</span>
          )}
        </div>
      </header>

      <nav className="tabs">
        <button className={`tab-btn ${tab === 'demo' ? 'active' : ''}`} onClick={() => setTab('demo')}>
          Tra cứu & Kiểm chứng Điều kiện (Demo)
        </button>
        <button className={`tab-btn ${tab === 'results' ? 'active' : ''}`} onClick={() => setTab('results')}>
          Kết quả Thực nghiệm M1–M5 & Ablation (Phase 5)
        </button>
      </nav>

      {tab === 'demo' ? (
        <>
          <section className="card">
            <h3 className="section-title">3 Kịch bản Bảo vệ Nhanh (1-click)</h3>
            <div className="scenario-grid">
              {scenarios.map((sc) => (
                <button
                  key={sc.id}
                  className="scenario-btn"
                  onClick={() => {
                    setQueryText(sc.query)
                    setActorRole(sc.actor_role)
                    setEventDate(sc.event_date)
                    handleRun({ query: sc.query, actor_role: sc.actor_role, event_date: sc.event_date })
                  }}
                >
                  <span className="scenario-tag">{sc.tag}</span>
                  <div className="scenario-title">{sc.title}</div>
                  <div className="scenario-hint">{sc.highlight_vi}</div>
                </button>
              ))}
            </div>

            <textarea
              className="query-textarea"
              value={queryText}
              onChange={(e) => setQueryText(e.target.value)}
              placeholder="Nhập tình huống pháp luật lao động (VD: Công ty đơn phương chấm dứt hợp đồng lao động với nhân viên đang nuôi con dưới 12 tháng...)..."
            />

            <div className="controls-row">
              <div className="control-group">
                <label>
                  Ngày xảy ra sự việc:
                  <input type="date" value={eventDate} onChange={(e) => setEventDate(e.target.value)} />
                </label>
                <label>
                  Vai trò:
                  <select value={actorRole} onChange={(e) => setActorRole(e.target.value as typeof actorRole)}>
                    <option value="auto">Tự động nhận diện</option>
                    <option value="employee">Người lao động (NLĐ)</option>
                    <option value="employer">Người sử dụng lao động (NSDLĐ)</option>
                    <option value="both">Cả hai phía</option>
                  </select>
                </label>
                <label>
                  <input
                    type="checkbox"
                    checked={compareNaive}
                    onChange={(e) => setCompareNaive(e.target.checked)}
                  />
                  So sánh M1 Naive RAG
                </label>
                <label>
                  <input type="checkbox" checked={useLlm} onChange={(e) => setUseLlm(e.target.checked)} />
                  Dùng Qwen3-4B (nếu bật)
                </label>
              </div>
              <button className="primary-btn" disabled={loading} onClick={() => handleRun()}>
                {loading ? 'Đang kiểm chứng điều kiện...' : 'Phân tích & Kiểm chứng'}
              </button>
            </div>
            {error && <p style={{ color: '#b91c1c', marginTop: 10 }}>Lỗi: {error}</p>}
          </section>

          {result && (
            <div className="workspace-grid">
              {/* CỘT TRÁI: Kết luận pháp lý + Câu trả lời 5 phần + So sánh M1 */}
              <div className="card">
                <div className={`verdict-banner verdict-${result.predicted_verdict}`}>
                  <div className="verdict-title">{result.verdict_label_vi}</div>
                  <div className="meta-chips">
                    <span className="chip">Mốc hiệu lực: {result.event_date}</span>
                    {result.comparison_date && (
                      <span className="chip">So sánh với: {result.comparison_date}</span>
                    )}
                    <span className="chip">Ý định: {result.question_intent}</span>
                    <span className="chip">Chế độ: {result.mode}</span>
                    <span className="chip">{result.latency_sec.toFixed(2)}s</span>
                  </div>
                </div>

                <h3 className="section-title">Phân tích & Giải đáp Có Cấu Trúc</h3>
                <div className="answer-prose">{result.answer_text}</div>

                {result.missing_info_questions.length > 0 && (
                  <div className="missing-box">
                    <strong>Thông tin bắt buộc cần bổ sung (Missing-Info Gate):</strong>
                    <ul style={{ margin: '6px 0 0', paddingLeft: 18 }}>
                      {result.missing_info_questions.map((q, i) => (
                        <li key={i} style={{ fontSize: '0.88rem' }}>{q}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.naive_comparison && (
                  <div className="naive-box">
                    <h4 style={{ margin: '0 0 6px', color: '#991b1b' }}>
                      Đối chứng: M1 Naive RAG (Không lọc thời gian, không kiểm chứng điều kiện)
                    </h4>
                    {result.naive_comparison.temporal_warnings.map((w, idx) => (
                      <div key={idx} style={{ fontSize: '0.83rem', color: '#b91c1c', fontWeight: 600 }}>
                        • {w}
                      </div>
                    ))}
                    <p style={{ fontSize: '0.84rem', whiteSpace: 'pre-wrap', margin: '8px 0 0' }}>
                      {result.naive_comparison.answer_text}
                    </p>
                  </div>
                )}

                <div className="disclaimer">{result.disclaimer}</div>
              </div>

              {/* CỘT PHẢI: Ma trận Điều kiện & Ngoại lệ + Căn cứ pháp lý có nhãn hiệu lực */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                <section className="card">
                  <h3 className="section-title">
                    <span>Bảng Kiểm Chứng Điều Kiện Bắt Buộc (C1 + C3)</span>
                    <span className="badge st-SATISFIED">{result.conditions.length} điều kiện</span>
                  </h3>
                  {result.conditions.map((c) => (
                    <div key={c.condition_id} className="matrix-item">
                      <div className="matrix-head">
                        <span>{c.description}</span>
                        <span className={`badge st-${c.status}`}>
                          {STATUS_LABEL_VI[c.status] || c.status}
                        </span>
                      </div>
                      <div className="matrix-rationale">{c.rationale}</div>
                      {c.citation && (
                        <div style={{ marginTop: 4 }}>
                          <button
                            style={{
                              border: 'none',
                              background: 'none',
                              padding: 0,
                              color: '#1d4ed8',
                              cursor: 'pointer',
                              fontSize: '0.78rem',
                              fontWeight: 600,
                            }}
                            onClick={() => openArticle(c.citation!)}
                          >
                            Xem căn cứ: {c.citation} →
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </section>

                <section className="card">
                  <h3 className="section-title">
                    <span>Kiểm Tra Ngoại Lệ & Bảo Vệ Đặc Biệt (C3)</span>
                    <span className="badge st-MISSING_INFO">{result.exceptions.length} mục rà soát</span>
                  </h3>
                  {result.exceptions.length === 0 ? (
                    <p style={{ fontSize: '0.85rem', color: '#64748b' }}>
                      Không có ngoại lệ gắn với sự kiện pháp lý này.
                    </p>
                  ) : (
                    result.exceptions.map((ex) => (
                      <div key={ex.exception_id} className="matrix-item">
                        <div className="matrix-head">
                          <span>{ex.description}</span>
                          <span className={`badge st-${ex.status}`}>
                            {STATUS_LABEL_VI[ex.status] || ex.status}
                          </span>
                        </div>
                        <div className="matrix-rationale">{ex.rationale}</div>
                        {ex.citation && (
                          <div style={{ marginTop: 4 }}>
                            <button
                              style={{
                                border: 'none',
                                background: 'none',
                                padding: 0,
                                color: '#1d4ed8',
                                cursor: 'pointer',
                                fontSize: '0.78rem',
                                fontWeight: 600,
                              }}
                              onClick={() => openArticle(ex.citation!)}
                            >
                              Xem căn cứ: {ex.citation} →
                            </button>
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </section>

                <section className="card">
                  <h3 className="section-title">
                    <span>Căn Cứ Pháp Lý & Hiệu Lực Thời Gian (C2)</span>
                    <span className="badge st-SATISFIED">Bấm để xem toàn văn</span>
                  </h3>
                  {result.citations.map((cit) => (
                    <div key={cit.unit_id} className="citation-card" onClick={() => openArticle(cit.unit_id)}>
                      <div className="citation-id">{cit.unit_id}</div>
                      <div className="citation-meta">
                        <span>{cit.doc_title}</span>
                        <span>• Hiệu lực: {cit.effective_from} → {cit.effective_to || 'Hiện hành'}</span>
                        <span className={`badge ${cit.is_valid_at_event_date ? 'st-SATISFIED' : 'st-VIOLATED'}`}>
                          {cit.is_valid_at_event_date ? 'Hợp lệ tại mốc sự việc' : 'Hết hiệu lực'}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.81rem', color: '#334155' }}>{cit.excerpt}...</div>
                    </div>
                  ))}

                  {result.graph_trace.length > 0 && (
                    <div style={{ marginTop: 10 }}>
                      <strong style={{ fontSize: '0.82rem' }}>Dấu vết Đồ thị Pháp lý (Neo4j):</strong>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 6 }}>
                        {result.graph_trace.slice(0, 6).map((e, i) => (
                          <span key={i} className="chip" style={{ fontFamily: 'monospace', fontSize: '0.72rem' }}>
                            {e.source_id.split(':').slice(-2).join(':')} —[{e.relation}]→{' '}
                            {e.target_id.split(':').slice(-2).join(':')}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </section>
              </div>
            </div>
          )}
        </>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <section className="card">
            <h3 className="section-title">Bảng 1: Main Table — Đối chứng M1 → M5 trên test.jsonl (N = 150)</h3>
            <div style={{ overflowX: 'auto' }}>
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
                  {(bench?.main_table || []).map((row) => (
                    <tr key={row.system} className={row.system === 'M5_ct_legalrag' ? 'highlight' : ''}>
                      <td>{row.system}</td>
                      <td>{pct(row['recall@5'])}</td>
                      <td>{pct(row['recall@10'])}</td>
                      <td>{Number(row.mrr || 0).toFixed(3)}</td>
                      <td>{pct(row.temporal_accuracy)}</td>
                      <td>{pct(row.citation_f1)}</td>
                      <td>{pct(row.hallucinated_citation_rate)}</td>
                      <td>{pct(row.condition_coverage)}</td>
                      <td>{pct(row.exception_coverage)}</td>
                      <td>{pct(row.answer_accuracy)}</td>
                      <td>{pct(row.faithfulness)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="card">
            <h3 className="section-title">Bảng 2: Ablation Study — Đóng góp từng thành phần C1 / C2 / C3 (N = 150)</h3>
            <div style={{ overflowX: 'auto' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Biến thể hệ thống</th>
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
                  {(bench?.ablation_table || []).map((row) => (
                    <tr key={row.system} className={row.system === 'M5_ct_legalrag' ? 'highlight' : ''}>
                      <td>{row.system}</td>
                      <td>{pct(row['recall@5'])}</td>
                      <td>{pct(row.temporal_accuracy)}</td>
                      <td>{pct(row.citation_f1)}</td>
                      <td>{pct(row.condition_coverage)}</td>
                      <td>{pct(row.exception_coverage)}</td>
                      <td>{pct(row.answer_accuracy)}</td>
                      <td>{pct(row.faithfulness)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}

      {activeArticle && (
        <div className="modal-backdrop" onClick={() => setActiveArticle(null)}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 style={{ margin: 0 }}>{activeArticle.unit_id}</h3>
              <button className="tab-btn" onClick={() => setActiveArticle(null)}>Đóng</button>
            </div>
            <p style={{ color: '#475569', fontSize: '0.86rem', margin: '6px 0' }}>
              {activeArticle.doc_title} • Hiệu lực: <strong>{activeArticle.effective_from}</strong> →{' '}
              <strong>{activeArticle.effective_to || 'Hiện hành'}</strong>
            </p>
            <div
              style={{
                background: '#f8fafc',
                border: '1px solid #e2e8f0',
                borderRadius: 10,
                padding: 14,
                whiteSpace: 'pre-wrap',
                fontSize: '0.9rem',
                marginTop: 10,
              }}
            >
              <strong>{activeArticle.context_header}</strong>
              {'\n\n'}
              {activeArticle.text}
            </div>

            {activeArticle.version_history.length > 0 && (
              <div style={{ marginTop: 14 }}>
                <strong style={{ fontSize: '0.88rem' }}>Lịch sử phiên bản & Sửa đổi theo thời gian:</strong>
                <ul style={{ margin: '6px 0 0', paddingLeft: 18, fontSize: '0.84rem' }}>
                  {activeArticle.version_history.map((v) => (
                    <li key={v.unit_id}>
                      <button
                        style={{
                          border: 'none',
                          background: 'none',
                          color: '#1d4ed8',
                          cursor: 'pointer',
                          fontWeight: v.unit_id === activeArticle.unit_id ? 700 : 400,
                          padding: 0,
                        }}
                        onClick={() => openArticle(v.unit_id)}
                      >
                        {v.unit_id}
                      </button>{' '}
                      ({v.effective_from} → {v.effective_to || 'Hiện hành'}, {v.status})
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default App
