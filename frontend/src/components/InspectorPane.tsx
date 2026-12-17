import { useState } from 'react'
import type { ArticleDetailResponse, QueryResponse } from '../types'
import { formatDateVi, formatShortUnit, RELATION_VI, STATUS_VI } from '../utils'
import { ArrowLeftIcon, CheckIcon, CloseIcon, CopyIcon, ShieldCheckIcon } from './Icons'

interface InspectorPaneProps {
  open: boolean
  onClose: () => void
  response: QueryResponse | null
  activeArticle: ArticleDetailResponse | null
  articleLoading: boolean
  onOpenArticle: (unitId: string) => void
  onCloseArticle: () => void
  onAskAboutArticle: (article: ArticleDetailResponse) => void
  onNotify: (msg: string) => void
}

export function InspectorPane({
  open,
  onClose,
  response,
  activeArticle,
  articleLoading,
  onOpenArticle,
  onCloseArticle,
  onAskAboutArticle,
  onNotify,
}: InspectorPaneProps) {
  const [tab, setTab] = useState<'checklist' | 'sources' | 'trace'>('checklist')
  const [copiedArticle, setCopiedArticle] = useState(false)

  if (!open) return null

  function handleCopyArticle(art: ArticleDetailResponse) {
    const full = `${art.doc_title} — Điều ${art.article_number}\nHiệu lực: ${formatDateVi(art.effective_from)} → ${formatDateVi(art.effective_to)}\n\n${art.text}`
    navigator.clipboard?.writeText(full)
    setCopiedArticle(true)
    onNotify('Đã sao chép toàn văn điều luật')
    setTimeout(() => setCopiedArticle(false), 1800)
  }

  return (
    <>
      <div className="inspector-backdrop" onClick={onClose} />
      <aside className="inspector" aria-label="Hồ sơ thẩm định pháp lý">
        {activeArticle ? (
          <>
            <div className="inspector-header">
              <button className="ghost-btn icon-inline" onClick={onCloseArticle}>
                <ArrowLeftIcon size={14} /> Quay lại
              </button>
              <div className="inspector-head-actions">
                <button
                  className="ghost-btn icon-inline"
                  title="Sao chép điều luật"
                  onClick={() => handleCopyArticle(activeArticle)}
                >
                  {copiedArticle ? <CheckIcon size={14} /> : <CopyIcon size={14} />}
                </button>
                <button className="link-accent-btn" onClick={() => onAskAboutArticle(activeArticle)}>
                  Hỏi điều này
                </button>
                <button className="icon-btn" title="Ẩn bảng thẩm định" onClick={onClose}>
                  <CloseIcon size={16} />
                </button>
              </div>
            </div>

            <div className="inspector-body reader-pane">
              <div className="reader-kicker">{activeArticle.doc_title}</div>
              <h2 className="reader-title">
                {activeArticle.article_number ? `Điều ${activeArticle.article_number}` : activeArticle.unit_id}
              </h2>
              <div className="reader-meta">
                <span
                  className={`flag ${
                    activeArticle.effective_to && activeArticle.effective_to < '2026-01-01' ? 'flag-err' : 'flag-ok'
                  }`}
                >
                  Hiệu lực: {formatDateVi(activeArticle.effective_from)} → {formatDateVi(activeArticle.effective_to)}
                </span>
                <span className="flag flag-muted">Phiên bản {activeArticle.version_tag}</span>
              </div>

              {activeArticle.context_header && (
                <div className="reader-breadcrumb">{activeArticle.context_header}</div>
              )}

              <div className="reader-text">{activeArticle.text}</div>

              {activeArticle.version_history.length > 1 && (
                <div className="reader-subblock">
                  <h4>Lịch sử hiệu lực & sửa đổi</h4>
                  <div className="timeline-list">
                    {activeArticle.version_history.map((v) => (
                      <button
                        key={v.unit_id}
                        className={`timeline-item ${v.unit_id === activeArticle.unit_id ? 'current' : ''}`}
                        onClick={() => onOpenArticle(v.unit_id)}
                      >
                        <strong>{v.version_tag}</strong>
                        <span>
                          {formatDateVi(v.effective_from)} → {formatDateVi(v.effective_to)}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {activeArticle.related_edges.length > 0 && (
                <div className="reader-subblock">
                  <h4>Điều khoản liên quan</h4>
                  <div className="edge-list">
                    {activeArticle.related_edges.slice(0, 8).map((e, i) => {
                      const target = e.source_id === activeArticle.unit_id ? e.target_id : e.source_id
                      return (
                        <button key={i} className="edge-btn" onClick={() => onOpenArticle(target)}>
                          <span className="edge-rel">{RELATION_VI[e.relation] || e.relation}</span>
                          <span>{formatShortUnit(target)}</span>
                        </button>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          </>
        ) : !response ? (
          <>
            <div className="inspector-header">
              <span className="inspector-title-inline">
                <ShieldCheckIcon size={16} /> Hồ sơ Thẩm định
              </span>
              <button className="icon-btn" title="Ẩn bảng thẩm định" onClick={onClose}>
                <CloseIcon size={16} />
              </button>
            </div>
            <div className="inspector-empty-body">
              <div className="empty-inspector-inner">
                <div className="empty-icon-circle">
                  <ShieldCheckIcon size={24} />
                </div>
                <h3>Hồ sơ Thẩm định Pháp lý</h3>
                <p>
                  Mỗi câu trả lời sẽ tự động kèm danh mục điều kiện bắt buộc, ngoại lệ bảo vệ và văn bản gốc đang có
                  hiệu lực tại đây để bạn đối chiếu trực tiếp.
                </p>
              </div>
            </div>
          </>
        ) : (
          <>
            <div className="inspector-header compact">
              <div className="inspector-tabs">
                <button className={tab === 'checklist' ? 'active' : ''} onClick={() => setTab('checklist')}>
                  Thẩm định ({response.conditions.length + response.exceptions.length})
                </button>
                <button className={tab === 'sources' ? 'active' : ''} onClick={() => setTab('sources')}>
                  Căn cứ ({response.citations.length})
                </button>
                <button className={tab === 'trace' ? 'active' : ''} onClick={() => setTab('trace')}>
                  Liên kết ({response.graph_trace.length})
                </button>
              </div>
              <button className="icon-btn" title="Ẩn bảng thẩm định (Ctrl+/)" onClick={onClose}>
                <CloseIcon size={16} />
              </button>
            </div>

            {articleLoading && <div className="inline-loading">Đang mở toàn văn điều khoản...</div>}

            <div className="inspector-body">
              {tab === 'checklist' && (
                <>
                  <div className="inspector-section">
                    <div className="inspector-sec-title">Điều kiện pháp lý bắt buộc</div>
                    {response.conditions.length === 0 ? (
                      <p className="muted-note">Không phát sinh điều kiện bắt buộc riêng biệt.</p>
                    ) : (
                      response.conditions.map((c) => {
                        const st = STATUS_VI[c.status] || { label: c.status, tone: 'muted' }
                        return (
                          <div key={c.condition_id} className="check-card">
                            <div className="check-head">
                              <span className="check-name">{c.description}</span>
                              <span className={`flag flag-${st.tone}`}>{st.label}</span>
                            </div>
                            <p className="check-note">{c.rationale}</p>
                            {c.citation && (
                              <button className="source-link" onClick={() => onOpenArticle(c.citation!)}>
                                Xem điều luật: {formatShortUnit(c.citation)} →
                              </button>
                            )}
                          </div>
                        )
                      })
                    )}
                  </div>

                  <div className="inspector-section">
                    <div className="inspector-sec-title">Ngoại lệ & Bảo vệ đặc biệt</div>
                    {response.exceptions.length === 0 ? (
                      <p className="muted-note">Không có ngoại lệ cản trở phát sinh.</p>
                    ) : (
                      response.exceptions.map((ex) => {
                        const st = STATUS_VI[ex.status] || { label: ex.status, tone: 'muted' }
                        return (
                          <div key={ex.exception_id} className="check-card">
                            <div className="check-head">
                              <span className="check-name">{ex.description}</span>
                              <span className={`flag flag-${st.tone}`}>{st.label}</span>
                            </div>
                            <p className="check-note">{ex.rationale}</p>
                            {ex.citation && (
                              <button className="source-link" onClick={() => onOpenArticle(ex.citation!)}>
                                Xem căn cứ: {formatShortUnit(ex.citation)} →
                              </button>
                            )}
                          </div>
                        )
                      })
                    )}
                  </div>
                </>
              )}

              {tab === 'sources' && (
                <div className="inspector-section">
                  <div className="inspector-sec-title">
                    Văn bản hiệu lực ({formatDateVi(response.event_date)}
                    {response.comparison_date ? ` & ${formatDateVi(response.comparison_date)}` : ''})
                  </div>
                  {response.citations.map((cit) => (
                    <div key={cit.unit_id} className="source-card" onClick={() => onOpenArticle(cit.unit_id)}>
                      <div className="source-card-top">
                        <strong className="source-title">{cit.display_label || formatShortUnit(cit.unit_id)}</strong>
                        <span className={`flag ${cit.is_valid_at_event_date ? 'flag-ok' : 'flag-err'}`}>
                          {cit.is_valid_at_event_date ? 'Đang hiệu lực' : 'Hết hiệu lực'}
                        </span>
                      </div>
                      <div className="source-dates">
                        Hiệu lực: {formatDateVi(cit.effective_from)} → {formatDateVi(cit.effective_to)}
                      </div>
                      <p className="source-excerpt">{cit.excerpt}...</p>
                      <span className="source-link">Mở toàn văn & lịch sử sửa đổi →</span>
                    </div>
                  ))}
                </div>
              )}

              {tab === 'trace' && (
                <div className="inspector-section">
                  <div className="inspector-sec-title">Mạng lưới dẫn chiếu & sửa đổi văn bản</div>
                  {response.graph_trace.length === 0 ? (
                    <p className="muted-note">Chưa có liên kết sửa đổi/dẫn chiếu trực tiếp cho truy vấn này.</p>
                  ) : (
                    <div className="edge-list">
                      {response.graph_trace.map((e, i) => (
                        <div key={i} className="trace-card">
                          <button className="source-link" onClick={() => onOpenArticle(e.source_id)}>
                            {formatShortUnit(e.source_id)}
                          </button>
                          <span className="edge-rel">{RELATION_VI[e.relation] || e.relation}</span>
                          <button className="source-link" onClick={() => onOpenArticle(e.target_id)}>
                            {formatShortUnit(e.target_id)}
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </>
        )}
      </aside>
    </>
  )
}
