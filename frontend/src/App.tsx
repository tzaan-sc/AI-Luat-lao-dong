import { useEffect, useRef, useState } from 'react'
import { api } from './api'
import { InspectorPane } from './components/InspectorPane'
import { ResearchBenchmarks } from './components/ResearchBenchmarks'
import { Sidebar } from './components/Sidebar'
import { StatuteLibrary } from './components/StatuteLibrary'
import type {
  ArticleDetailResponse,
  BenchmarkResultsResponse,
  ChatMessage,
  ConsultationSession,
  HealthResponse,
  QueryResponse,
} from './types'
import { formatDateVi, formatShortUnit, renderRichLegalText } from './utils'

const STORAGE_KEY = 'laodongai_sessions_v1'

const STARTER_PROMPTS = [
  {
    category: 'Chấm dứt hợp đồng & Bảo vệ đặc biệt',
    title: 'Đơn phương chấm dứt khi nhân viên đang nuôi con nhỏ',
    actorRole: 'employer' as const,
    eventDate: '2026-05-10',
    query:
      'Ngày 10/05/2026, anh Quân ký hợp đồng lao động 24 tháng, thường xuyên không đạt KPI theo quy chế đánh giá. Công ty báo trước đủ 30 ngày để đơn phương chấm dứt hợp đồng nhưng anh Quân đang nuôi con 08 tháng tuổi. Công ty thực hiện như vậy có đúng luật không?',
  },
  {
    category: 'Bảo hiểm thất nghiệp • So sánh 2025 & 2026',
    title: 'Thay đổi điều kiện hưởng trợ cấp thất nghiệp theo Luật mới',
    actorRole: 'employee' as const,
    eventDate: '2026-08-15',
    query:
      'So sánh điều kiện loại trừ hưởng trợ cấp thất nghiệp liên quan đến lương hưu và thời điểm bắt đầu hưởng giữa tháng 10/2025 (Luật Việc làm 38/2013) và tháng 08/2026 (Luật Việc làm 74/2025)?',
  },
  {
    category: 'Nghỉ thai sản • Hiệu lực từ 01/07/2026',
    title: 'Thời gian nghỉ thai sản khi sinh con thứ hai năm 2026',
    actorRole: 'employee' as const,
    eventDate: '2026-08-20',
    query:
      'Ngày 20/08/2026, chị Thảo sinh con thứ hai (sinh một con bình thường). Theo quy định đang có hiệu lực tại thời điểm sinh, chị Thảo được nghỉ thai sản mấy tháng?',
  },
  {
    category: 'Thẩm định nhanh tình huống',
    title: 'Công ty báo trước 15 ngày rồi cho nghỉ việc có hợp pháp?',
    actorRole: 'employee' as const,
    eventDate: '2026-05-10',
    query:
      'Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy là đúng hay sai luật?',
  },
]

function createEmptySession(): ConsultationSession {
  return {
    id: `sess_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
    title: 'Phiên tư vấn mới',
    updatedAt: new Date().toISOString(),
    actorRole: 'auto',
    eventDate: '2026-05-10',
    messages: [],
  }
}

function loadInitialSessions(): ConsultationSession[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw) as ConsultationSession[]
      if (Array.isArray(parsed) && parsed.length > 0) return parsed
    }
  } catch {
    /* ignore */
  }
  return [createEmptySession()]
}

export function App() {
  const [activeView, setActiveView] = useState<'assistant' | 'library' | 'research'>('assistant')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [bench, setBench] = useState<BenchmarkResultsResponse | null>(null)

  const [sessions, setSessions] = useState<ConsultationSession[]>(loadInitialSessions)
  const [activeSessionId, setActiveSessionId] = useState<string>(() => loadInitialSessions()[0].id)
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [selectedResponse, setSelectedResponse] = useState<QueryResponse | null>(null)
  const [activeArticle, setActiveArticle] = useState<ArticleDetailResponse | null>(null)
  const [articleLoading, setArticleLoading] = useState(false)
  const [copiedId, setCopiedId] = useState<string | null>(null)

  // Tùy chọn chuyên gia (ẩn gọn trong tab Độ tin cậy, mặc định tắt cho trải nghiệm người dùng tự nhiên)
  const [compareNaive, setCompareNaive] = useState(false)
  const [useLlm, setUseLlm] = useState(true)

  const endRef = useRef<HTMLDivElement | null>(null)

  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0]

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions.slice(0, 20)))
    } catch {
      /* ignore quota */
    }
  }, [sessions])

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth(null))
    api.benchmarkResults().then(setBench).catch(() => {})
  }, [])

  // Khi chuyển phiên, tự động đồng bộ hồ sơ kiểm chứng của câu trả lời gần nhất
  useEffect(() => {
    const lastAssistant = [...(activeSession?.messages || [])]
      .reverse()
      .find((m) => m.role === 'assistant' && m.response)
    setSelectedResponse(lastAssistant?.response || null)
    setActiveArticle(null)
  }, [activeSessionId])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [activeSession?.messages.length, sending])

  function updateActiveSession(updater: (s: ConsultationSession) => ConsultationSession) {
    setSessions((prev) => prev.map((s) => (s.id === activeSession.id ? updater(s) : s)))
  }

  function handleNewSession() {
    const fresh = createEmptySession()
    setSessions((prev) => [fresh, ...prev])
    setActiveSessionId(fresh.id)
    setSelectedResponse(null)
    setActiveArticle(null)
    setDraft('')
    setError(null)
  }

  function handleDeleteSession(id: string) {
    setSessions((prev) => {
      const next = prev.filter((s) => s.id !== id)
      if (next.length === 0) {
        const fresh = createEmptySession()
        setActiveSessionId(fresh.id)
        return [fresh]
      }
      if (id === activeSessionId) {
        setActiveSessionId(next[0].id)
      }
      return next
    })
  }

  async function sendMessage(
    customText?: string,
    overrideMeta?: { actorRole?: ConsultationSession['actorRole']; eventDate?: string },
  ) {
    const text = (customText ?? draft).trim()
    if (!text || sending) return

    const roleToUse = overrideMeta?.actorRole ?? activeSession.actorRole
    const dateToUse = overrideMeta?.eventDate ?? activeSession.eventDate

    const userMsg: ChatMessage = {
      id: `msg_${Date.now()}_u`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    }

    const historyPayload = activeSession.messages.map((m) => ({
      role: m.role,
      content: m.content,
    }))

    setDraft('')
    setError(null)
    setSending(true)
    setActiveArticle(null)

    updateActiveSession((s) => ({
      ...s,
      title: s.messages.length === 0 ? text.slice(0, 52) + (text.length > 52 ? '…' : '') : s.title,
      actorRole: roleToUse,
      eventDate: dateToUse,
      updatedAt: new Date().toISOString(),
      messages: [...s.messages, userMsg],
    }))

    try {
      const resp = await api.query({
        query: text,
        actor_role: roleToUse,
        event_date: dateToUse || null,
        conversation_history: historyPayload,
        compare_naive: compareNaive,
        use_llm: useLlm,
      })

      const botMsg: ChatMessage = {
        id: `msg_${Date.now()}_a`,
        role: 'assistant',
        content: resp.answer_text,
        timestamp: new Date().toISOString(),
        response: resp,
      }

      updateActiveSession((s) => ({
        ...s,
        updatedAt: new Date().toISOString(),
        messages: [...s.messages, botMsg],
      }))
      setSelectedResponse(resp)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Không thể kết nối máy chủ phân tích pháp lý. Vui lòng kiểm tra Backend FastAPI (:8000).',
      )
    } finally {
      setSending(false)
    }
  }

  async function openArticle(unitId: string) {
    setArticleLoading(true)
    try {
      const detail = await api.article(unitId)
      setActiveArticle(detail)
    } catch {
      /* ignore */
    } finally {
      setArticleLoading(false)
    }
  }

  function handleAskAboutArticle(article: ArticleDetailResponse) {
    const fresh = createEmptySession()
    setSessions((prev) => [fresh, ...prev])
    setActiveSessionId(fresh.id)
    setActiveView('assistant')
    setActiveArticle(null)
    setDraft(
      `Giải thích chi tiết các điều kiện áp dụng và lưu ý thực tế của Điều ${article.article_number} (${article.doc_title})?`,
    )
  }

  function copyAnswer(msg: ChatMessage) {
    const cits = (msg.response?.citations || []).map((c) => `- ${c.display_label}`).join('\n')
    const full = `${msg.content}${cits ? `\n\nCăn cứ pháp lý:\n${cits}` : ''}`
    navigator.clipboard?.writeText(full)
    setCopiedId(msg.id)
    setTimeout(() => setCopiedId(null), 1800)
  }

  return (
    <div className="platform-root">
      <Sidebar
        activeView={activeView}
        onSelectView={setActiveView}
        sessions={sessions}
        activeSessionId={activeSession.id}
        onNewSession={handleNewSession}
        onSelectSession={setActiveSessionId}
        onDeleteSession={handleDeleteSession}
        health={health}
        mobileOpen={mobileMenuOpen}
        onCloseMobile={() => setMobileMenuOpen(false)}
      />

      <div className="platform-main">
        <header className="mobile-bar">
          <button className="ghost-btn" onClick={() => setMobileMenuOpen((v) => !v)}>
            ☰ Menu
          </button>
          <strong>LaoĐộngAI</strong>
          <button className="ghost-btn" onClick={handleNewSession}>
            ＋ Mới
          </button>
        </header>

        {activeView === 'assistant' && (
          <div className="assistant-workspace">
            <section className="chat-column">
              <div className="chat-header">
                <div>
                  <div className="chat-title">{activeSession.title}</div>
                  <div className="chat-sub">
                    Hỏi đáp đối chiếu trực tiếp văn bản pháp luật lao động có hiệu lực theo mốc thời gian
                  </div>
                </div>
                <div className="chat-header-meta">
                  <span className="pill-soft">Mốc áp dụng: {formatDateVi(activeSession.eventDate)}</span>
                </div>
              </div>

              <div className="chat-scroll">
                {activeSession.messages.length === 0 ? (
                  <div className="welcome-wrap">
                    <div className="welcome-badge">Trợ lý Pháp luật Lao động Việt Nam • Cập nhật 2026</div>
                    <h1 className="welcome-title">
                      Tôi có thể hỗ trợ tra cứu và thẩm định tình huống lao động nào cho bạn?
                    </h1>
                    <p className="welcome-desc">
                      Mô tả tình huống thực tế của bạn — hệ thống sẽ tự động rà soát các điều kiện bắt buộc, ngoại lệ bảo
                      vệ đặc biệt và dẫn chiếu đúng văn bản đang có hiệu lực tại ngày xảy ra sự việc.
                    </p>

                    <div className="starter-grid">
                      {STARTER_PROMPTS.map((sp, i) => (
                        <button
                          key={i}
                          className="starter-card"
                          onClick={() =>
                            sendMessage(sp.query, { actorRole: sp.actorRole, eventDate: sp.eventDate })
                          }
                        >
                          <div className="starter-cat">{sp.category}</div>
                          <div className="starter-title">{sp.title}</div>
                          <div className="starter-preview">{sp.query.slice(0, 95)}…</div>
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="messages-list">
                    {activeSession.messages.map((msg) =>
                      msg.role === 'user' ? (
                        <div key={msg.id} className="msg-row msg-user">
                          <div className="user-bubble">{msg.content}</div>
                        </div>
                      ) : (
                        <div
                          key={msg.id}
                          className={`msg-row msg-assistant ${
                            selectedResponse && msg.response === selectedResponse ? 'selected' : ''
                          }`}
                          onClick={() => {
                            if (msg.response) {
                              setSelectedResponse(msg.response)
                              setActiveArticle(null)
                            }
                          }}
                        >
                          <div className="assistant-card">
                            {msg.response && (
                              <div className={`verdict-strip verdict-${msg.response.predicted_verdict}`}>
                                <span className="verdict-dot" />
                                <span className="verdict-text">{msg.response.verdict_label_vi}</span>
                                <span className="verdict-date">
                                  Mốc {formatDateVi(msg.response.event_date)}
                                  {msg.response.comparison_date
                                    ? ` vs ${formatDateVi(msg.response.comparison_date)}`
                                    : ''}
                                </span>
                              </div>
                            )}

                            <div className="assistant-prose">{renderRichLegalText(msg.content)}</div>

                            {msg.response && msg.response.missing_info_questions.length > 0 && (
                              <div className="followup-box">
                                <div className="followup-title">
                                  Để thẩm định chính xác hơn, bạn vui lòng làm rõ thêm:
                                </div>
                                <ul>
                                  {msg.response.missing_info_questions.map((q, idx) => (
                                    <li key={idx}>{q}</li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {msg.response && msg.response.citations.length > 0 && (
                              <div className="inline-cits">
                                {msg.response.citations.slice(0, 5).map((cit) => (
                                  <button
                                    key={cit.unit_id}
                                    className="cit-chip"
                                    onClick={(e) => {
                                      e.stopPropagation()
                                      setSelectedResponse(msg.response!)
                                      openArticle(cit.unit_id)
                                    }}
                                  >
                                    📖 {cit.display_label || formatShortUnit(cit.unit_id)}
                                  </button>
                                ))}
                              </div>
                            )}

                            {msg.response?.naive_comparison && (
                              <div className="naive-compare-box">
                                <strong>Đối chứng M1 Naive RAG:</strong>
                                {msg.response.naive_comparison.temporal_warnings.map((w, idx) => (
                                  <div key={idx} className="naive-warn">
                                    • {w}
                                  </div>
                                ))}
                                <p>{msg.response.naive_comparison.answer_text}</p>
                              </div>
                            )}

                            <div className="msg-actions">
                              <button
                                className="action-btn"
                                onClick={(e) => {
                                  e.stopPropagation()
                                  copyAnswer(msg)
                                }}
                              >
                                {copiedId === msg.id ? '✓ Đã sao chép' : 'Sao chép nội dung'}
                              </button>
                              {msg.response && (
                                <span className="msg-meta-note">
                                  Đã đối chiếu {msg.response.conditions.length} điều kiện •{' '}
                                  {msg.response.citations.length} căn cứ pháp lý
                                </span>
                              )}
                            </div>
                          </div>
                        </div>
                      ),
                    )}

                    {sending && (
                      <div className="msg-row msg-assistant">
                        <div className="assistant-card thinking-card">
                          <span className="pulse-dot" /> Đang đối chiếu văn bản luật có hiệu lực và kiểm tra điều kiện…
                        </div>
                      </div>
                    )}
                    {error && <div className="error-banner">{error}</div>}
                    <div ref={endRef} />
                  </div>
                )}
              </div>

              <div className="composer-wrap">
                <div className="composer-box">
                  <textarea
                    className="composer-input"
                    rows={2}
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault()
                        sendMessage()
                      }
                    }}
                    placeholder="Nhập câu hỏi hoặc bổ sung thêm tình tiết (Enter để gửi, Shift+Enter xuống dòng)..."
                  />
                  <div className="composer-toolbar">
                    <div className="composer-filters">
                      <label className="tool-chip">
                        <span>Vai trò:</span>
                        <select
                          value={activeSession.actorRole}
                          onChange={(e) =>
                            updateActiveSession((s) => ({
                              ...s,
                              actorRole: e.target.value as ConsultationSession['actorRole'],
                            }))
                          }
                        >
                          <option value="auto">Tự động</option>
                          <option value="employee">Người lao động</option>
                          <option value="employer">Doanh nghiệp</option>
                          <option value="both">Cả hai phía</option>
                        </select>
                      </label>
                      <label className="tool-chip">
                        <span>Ngày sự việc:</span>
                        <input
                          type="date"
                          value={activeSession.eventDate}
                          onChange={(e) =>
                            updateActiveSession((s) => ({ ...s, eventDate: e.target.value }))
                          }
                        />
                      </label>
                    </div>
                    <button
                      className="send-btn"
                      disabled={sending || !draft.trim()}
                      onClick={() => sendMessage()}
                    >
                      {sending ? 'Đang xử lý…' : 'Gửi câu hỏi ↑'}
                    </button>
                  </div>
                </div>
                <div className="composer-disclaimer">
                  Thông tin do LaoĐộngAI tổng hợp từ văn bản pháp luật chính thức mang tính tham khảo và hỗ trợ đối chiếu, không thay thế tư vấn pháp lý chính thức của luật sư.
                </div>
              </div>
            </section>

            <InspectorPane
              response={selectedResponse}
              activeArticle={activeArticle}
              articleLoading={articleLoading}
              onOpenArticle={openArticle}
              onCloseArticle={() => setActiveArticle(null)}
              onAskAboutArticle={handleAskAboutArticle}
            />
          </div>
        )}

        {activeView === 'library' && <StatuteLibrary onAskAboutArticle={handleAskAboutArticle} />}

        {activeView === 'research' && (
          <ResearchBenchmarks
            bench={bench}
            compareNaive={compareNaive}
            onToggleCompareNaive={setCompareNaive}
            useLlm={useLlm}
            onToggleUseLlm={setUseLlm}
          />
        )}
      </div>
    </div>
  )
}

export default App
