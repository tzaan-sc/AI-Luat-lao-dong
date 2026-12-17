import type { ConsultationSession, HealthResponse } from '../types'

interface SidebarProps {
  activeView: 'assistant' | 'library' | 'research'
  onSelectView: (v: 'assistant' | 'library' | 'research') => void
  sessions: ConsultationSession[]
  activeSessionId: string
  onNewSession: () => void
  onSelectSession: (id: string) => void
  onDeleteSession: (id: string) => void
  health: HealthResponse | null
  mobileOpen: boolean
  onCloseMobile: () => void
}

export function Sidebar({
  activeView,
  onSelectView,
  sessions,
  activeSessionId,
  onNewSession,
  onSelectSession,
  onDeleteSession,
  health,
  mobileOpen,
  onCloseMobile,
}: SidebarProps) {
  const llmOnline = health?.services?.llm?.status === 'ok'

  return (
    <aside className={`sidebar ${mobileOpen ? 'open' : ''}`}>
      <div className="brand-block">
        <div className="brand-logo" aria-hidden="true">⚖</div>
        <div>
          <div className="brand-name">LaoĐộngAI</div>
          <div className="brand-sub">Pháp luật Lao động VN • 2026</div>
        </div>
      </div>

      <button
        className="new-chat-btn"
        onClick={() => {
          onNewSession()
          onSelectView('assistant')
          onCloseMobile()
        }}
      >
        <span>＋</span> Phiên tư vấn mới
      </button>

      <nav className="nav-section">
        <div className="nav-label">KHÔNG GIAN LÀM VIỆC</div>
        <button
          className={`nav-item ${activeView === 'assistant' ? 'active' : ''}`}
          onClick={() => {
            onSelectView('assistant')
            onCloseMobile()
          }}
        >
          <span>💬</span> Trợ lý Pháp lý
        </button>
        <button
          className={`nav-item ${activeView === 'library' ? 'active' : ''}`}
          onClick={() => {
            onSelectView('library')
            onCloseMobile()
          }}
        >
          <span>📚</span> Kho Văn bản Luật
          {health && <span className="nav-count">{health.corpus_units}</span>}
        </button>
      </nav>

      <div className="sessions-section">
        <div className="nav-label">PHIÊN TƯ VẤN GẦN ĐÂY</div>
        <div className="sessions-list">
          {sessions.length === 0 ? (
            <div className="sessions-empty">Chưa có phiên tư vấn nào</div>
          ) : (
            sessions.map((s) => (
              <div
                key={s.id}
                className={`session-row ${s.id === activeSessionId && activeView === 'assistant' ? 'active' : ''}`}
                onClick={() => {
                  onSelectSession(s.id)
                  onSelectView('assistant')
                  onCloseMobile()
                }}
              >
                <span className="session-title" title={s.title}>
                  {s.title}
                </span>
                {sessions.length > 1 && (
                  <button
                    className="session-del"
                    title="Xóa phiên"
                    onClick={(e) => {
                      e.stopPropagation()
                      onDeleteSession(s.id)
                    }}
                  >
                    ×
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      </div>

      <div className="sidebar-footer">
        <button
          className={`nav-item subtle ${activeView === 'research' ? 'active' : ''}`}
          onClick={() => {
            onSelectView('research')
            onCloseMobile()
          }}
        >
          <span>📊</span> Độ tin cậy & Dữ liệu kiểm định
        </button>
        <div className="engine-status">
          <span className={`status-dot ${health ? 'dot-ok' : 'dot-warn'}`} />
          <span>
            {!health
              ? 'Đang kết nối máy chủ...'
              : llmOnline
                ? 'Qwen3-4B Trực tuyến • BLLĐ 2026'
                : 'Hệ thống sẵn sàng • BLLĐ 2026'}
          </span>
        </div>
      </div>
    </aside>
  )
}
