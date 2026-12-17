import { useEffect, useState } from 'react'
import { api } from '../api'
import type { ArticleDetailResponse, ArticleSearchHit, DocumentSummaryItem } from '../types'
import { formatDateVi, formatShortUnit, RELATION_VI } from '../utils'

interface StatuteLibraryProps {
  onAskAboutArticle: (article: ArticleDetailResponse) => void
}

export function StatuteLibrary({ onAskAboutArticle }: StatuteLibraryProps) {
  const [docs, setDocs] = useState<DocumentSummaryItem[]>([])
  const [query, setQuery] = useState('')
  const [selectedDoc, setSelectedDoc] = useState('')
  const [effectiveDate, setEffectiveDate] = useState('2026-12-10')
  const [level, setLevel] = useState<'Article' | 'all'>('Article')

  const [hits, setHits] = useState<ArticleSearchHit[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [selectedArticle, setSelectedArticle] = useState<ArticleDetailResponse | null>(null)

  useEffect(() => {
    api.documents().then(setDocs).catch(() => {})
  }, [])

  useEffect(() => {
    let active = true
    setLoading(true)
    const timer = setTimeout(() => {
      api
        .searchArticles({
          q: query.trim() || undefined,
          doc_code: selectedDoc || undefined,
          event_date: effectiveDate || undefined,
          level,
          limit: 40,
        })
        .then((res) => {
          if (!active) return
          setHits(res.items)
          setTotal(res.total)
          if (res.items.length > 0 && !selectedArticle) {
            api.article(res.items[0].unit_id).then((d) => active && setSelectedArticle(d)).catch(() => {})
          }
        })
        .catch(() => {})
        .finally(() => active && setLoading(false))
    }, 200)
    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [query, selectedDoc, effectiveDate, level])

  async function openDetail(unitId: string) {
    try {
      const d = await api.article(unitId)
      setSelectedArticle(d)
    } catch {
      /* ignore */
    }
  }

  return (
    <div className="library-shell">
      <div className="library-header">
        <div>
          <h2 className="page-title">Kho Văn bản Pháp luật Lao động</h2>
          <p className="page-sub">
            Tra cứu toàn văn 7 văn bản quy phạm pháp luật chính thức, lọc theo ngày hiệu lực và xem lịch sử sửa đổi năm 2026.
          </p>
        </div>

        <div className="library-controls">
          <input
            className="search-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Tìm theo từ khóa hoặc số điều (VD: Điều 36, thai sản con thứ hai, trợ cấp thất nghiệp, điện tử...)"
          />
          <label className="compact-field">
            Hiệu lực tại ngày
            <input type="date" value={effectiveDate} onChange={(e) => setEffectiveDate(e.target.value)} />
          </label>
          <select
            className="compact-select"
            value={level}
            onChange={(e) => setLevel(e.target.value as 'Article' | 'all')}
          >
            <option value="Article">Xem theo Điều</option>
            <option value="all">Gồm cả Khoản & Điểm</option>
          </select>
        </div>

        <div className="doc-pills">
          <button
            className={`doc-pill ${selectedDoc === '' ? 'active' : ''}`}
            onClick={() => setSelectedDoc('')}
          >
            Tất cả văn bản
          </button>
          {docs.map((d) => (
            <button
              key={d.doc_code}
              className={`doc-pill ${selectedDoc === d.doc_code ? 'active' : ''}`}
              onClick={() => setSelectedDoc(d.doc_code)}
            >
              <span className={`mini-dot ${d.status === 'active' ? 'dot-ok' : 'dot-muted'}`} />
              {d.title} ({d.article_count})
            </button>
          ))}
        </div>
      </div>

      <div className="library-split">
        <div className="library-list">
          <div className="list-meta">
            {loading ? 'Đang tra cứu...' : `Hiển thị ${hits.length} / ${total} điều khoản phù hợp`}
          </div>
          {hits.map((h) => (
            <div
              key={h.unit_id}
              className={`lib-item ${selectedArticle?.unit_id === h.unit_id ? 'active' : ''}`}
              onClick={() => openDetail(h.unit_id)}
            >
              <div className="lib-item-top">
                <strong>{h.display_label}</strong>
                <span className={`flag ${h.effective_to && h.effective_to < '2026-01-01' ? 'flag-err' : 'flag-ok'}`}>
                  {formatDateVi(h.effective_from)} → {formatDateVi(h.effective_to)}
                </span>
              </div>
              <p className="lib-excerpt">{h.excerpt}...</p>
            </div>
          ))}
        </div>

        <div className="library-reader">
          {selectedArticle ? (
            <div className="reader-pane">
              <div className="reader-top-bar">
                <div>
                  <div className="reader-kicker">{selectedArticle.doc_title}</div>
                  <h2 className="reader-title">
                    {selectedArticle.article_number ? `Điều ${selectedArticle.article_number}` : selectedArticle.unit_id}
                  </h2>
                </div>
                <button className="primary-btn" onClick={() => onAskAboutArticle(selectedArticle)}>
                  💬 Hỏi Trợ lý về điều này
                </button>
              </div>

              <div className="reader-meta">
                <span className={`flag ${selectedArticle.effective_to && selectedArticle.effective_to < '2026-01-01' ? 'flag-err' : 'flag-ok'}`}>
                  Hiệu lực: {formatDateVi(selectedArticle.effective_from)} → {formatDateVi(selectedArticle.effective_to)}
                </span>
                <span className="flag flag-muted">Mã chuẩn: {selectedArticle.unit_id}</span>
              </div>

              {selectedArticle.context_header && (
                <div className="reader-breadcrumb">{selectedArticle.context_header}</div>
              )}

              <div className="reader-text">{selectedArticle.text}</div>

              {selectedArticle.version_history.length > 1 && (
                <div className="reader-subblock">
                  <h4>Lịch sử phiên bản & sửa đổi theo thời gian</h4>
                  <div className="timeline-list">
                    {selectedArticle.version_history.map((v) => (
                      <button
                        key={v.unit_id}
                        className={`timeline-item ${v.unit_id === selectedArticle.unit_id ? 'current' : ''}`}
                        onClick={() => openDetail(v.unit_id)}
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

              {selectedArticle.related_edges.length > 0 && (
                <div className="reader-subblock">
                  <h4>Quan hệ hướng dẫn, ngoại lệ & sửa đổi</h4>
                  <div className="edge-list">
                    {selectedArticle.related_edges.slice(0, 10).map((e, i) => {
                      const target = e.source_id === selectedArticle.unit_id ? e.target_id : e.source_id
                      return (
                        <button key={i} className="edge-btn" onClick={() => openDetail(target)}>
                          <span className="edge-rel">{RELATION_VI[e.relation] || e.relation}</span>
                          <span>{formatShortUnit(target)}</span>
                        </button>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="empty-inspector-inner">Chọn một điều khoản ở danh sách bên trái để đọc toàn văn.</div>
          )}
        </div>
      </div>
    </div>
  )
}
