import { useMemo, useState } from 'react'
import type { ConsultationSession, HealthResponse } from '../types'
import { groupSessionsByDate } from '../utils'
import {
  BookIcon,
  ChartIcon,
  ChatIcon,
  CheckIcon,
  CloseIcon,
  EditIcon,
  MoonIcon,
  PanelLeftIcon,
  PinIcon,
  PlusIcon,
  ScaleIcon,
  SearchIcon,
  SunIcon,
  TrashIcon,
} from './Icons'

interface SidebarProps {
  activeView: 'assistant' | 'library' | 'research'
  onSelectView: (v: 'assistant' | 'library' | 'research') => void
  sessions: ConsultationSession[]
  activeSessionId: string
  onNewSession: () => void
  onSelectSession: (id: string) => void
  onDeleteSession: (id: string) => void
  onRenameSession: (id: string, newTitle: string) => void
  onTogglePinSession: (id: string) => void
  health: HealthResponse | null
  collapsed: boolean
  onToggleCollapse: () => void
  mobileOpen: boolean
  onCloseMobile: () => void
  theme: 'light' | 'dark'
  onToggleTheme: () => void
}

export function Sidebar({
  activeView,
  onSelectView,
  sessions,
  activeSessionId,
  onNewSession,
  onSelectSession,
  onDeleteSession,
  onRenameSession,
  onTogglePinSession,
  health,
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile,
  theme,
  onToggleTheme,
}: SidebarProps) {
  const [search, setSearch] = useState('')
  const [renamingId, setRenamingId] = useState<string | null>(null)
  const [renameDraft, setRenameDraft] = useState('')

  const llmOnline = health?.services?.llm?.status === 'ok'

  const filteredGroups = useMemo(() => {
    const q = search.trim().toLowerCase()
    const list = q
      ? sessions.filter(
          (s) =>
            s.title.toLowerCase().includes(q) ||
            s.messages.some((m) => m.content.toLowerCase().includes(q)),
        )
      : sessions
    return groupSessionsByDate(list)
  }, [sessions, search])

  function startRename(s: ConsultationSession) {
    setRenamingId(s.id)
    setRenameDraft(s.title)
  }

  function commitRename(id: string) {
    const trimmed = renameDraft.trim()
    if (trimmed) onRenameSession(id, trimmed)
    setRenamingId(null)
  }

  return (
    <>
      {mobileOpen && <div className="sidebar-backdrop" onClick={onCloseMobile} />}
      <aside className={`sidebar ${collapsed ? 'collapsed' : ''} ${mobileOpen ? 'open' : ''}`}>
        <div className="sidebar-top">
          <div className="brand-block">
            <div className="brand-logo" aria-hidden="true">
              <ScaleIcon size={18} />
            </div>
            <div className="brand-text">
              <div className="brand-name">LaoĐộngAI</div>
              <div className="brand-sub">Pháp luật Lao động VN</div>
            </div>
          </div>
          <button
            className="sidebar-icon-btn desktop-only"
            title="Thu gọn thanh bên"
            onClick={onToggleCollapse}
          >
            <PanelLeftIcon size={16} />
          </button>
          <button
            className="sidebar-icon-btn mobile-only"
            title="Đóng menu"
            onClick={onCloseMobile}
          >
            <CloseIcon size={16} />
          </button>
        </div>

        <button
          className="new-chat-btn"
          onClick={() => {
            onNewSession()
            onSelectView('assistant')
            onCloseMobile()
          }}
        >
          <PlusIcon size={16} />
          <span>Phiên tư vấn mới</span>
          <kbd className="kbd-hint">Ctrl+K</kbd>
        </button>

        <nav className="nav-section">
          <button
            className={`nav-item ${activeView === 'assistant' ? 'active' : ''}`}
            onClick={() => {
              onSelectView('assistant')
              onCloseMobile()
            }}
          >
            <ChatIcon size={16} />
            <span>Trợ lý Pháp lý</span>
          </button>
          <button
            className={`nav-item ${activeView === 'library' ? 'active' : ''}`}
            onClick={() => {
              onSelectView('library')
              onCloseMobile()
            }}
          >
            <BookIcon size={16} />
            <span>Kho Văn bản Luật</span>
            {health && <span className="nav-count">{health.corpus_units.toLocaleString('vi-VN')}</span>}
          </button>
        </nav>

        <div className="sessions-section">
          <div className="session-search-wrap">
            <SearchIcon size={14} className="session-search-icon" />
            <input
              type="text"
              className="session-search-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm cuộc trò chuyện..."
            />
            {search && (
              <button className="search-clear" onClick={() => setSearch('')} title="Xóa tìm kiếm">
                <CloseIcon size={12} />
              </button>
            )}
          </div>

          <div className="sessions-list">
            {filteredGroups.length === 0 ? (
              <div className="sessions-empty">
                {search ? 'Không tìm thấy phiên phù hợp' : 'Chưa có phiên tư vấn nào'}
              </div>
            ) : (
              filteredGroups.map((group) => (
                <div key={group.label} className="session-group">
                  <div className="nav-label">{group.label}</div>
                  {group.items.map((s) => {
                    const isActive = s.id === activeSessionId && activeView === 'assistant'
                    const isRenaming = renamingId === s.id
                    return (
                      <div
                        key={s.id}
                        className={`session-row ${isActive ? 'active' : ''}`}
                        onClick={() => {
                          if (isRenaming) return
                          onSelectSession(s.id)
                          onSelectView('assistant')
                          onCloseMobile()
                        }}
                      >
                        {isRenaming ? (
                          <div className="session-rename-row" onClick={(e) => e.stopPropagation()}>
                            <input
                              className="session-rename-input"
                              autoFocus
                              value={renameDraft}
                              onChange={(e) => setRenameDraft(e.target.value)}
                              onKeyDown={(e) => {
                                if (e.key === 'Enter') commitRename(s.id)
                                if (e.key === 'Escape') setRenamingId(null)
                              }}
                              onBlur={() => commitRename(s.id)}
                            />
                            <button
                              className="session-act-btn"
                              onMouseDown={(e) => {
                                e.preventDefault()
                                commitRename(s.id)
                              }}
                              title="Lưu tên"
                            >
                              <CheckIcon size={13} />
                            </button>
                          </div>
                        ) : (
                          <>
                            <span className="session-title" title={s.title}>
                              {s.pinned && <PinIcon size={12} className="pin-inline" />}
                              {s.title}
                            </span>
                            <div className="session-actions" onClick={(e) => e.stopPropagation()}>
                              <button
                                className={`session-act-btn ${s.pinned ? 'pinned' : ''}`}
                                title={s.pinned ? 'Bỏ ghim' : 'Ghim lên đầu'}
                                onClick={() => onTogglePinSession(s.id)}
                              >
                                <PinIcon size={13} />
                              </button>
                              <button
                                className="session-act-btn"
                                title="Đổi tên"
                                onClick={() => startRename(s)}
                              >
                                <EditIcon size={13} />
                              </button>
                              <button
                                className="session-act-btn danger"
                                title="Xóa phiên"
                                onClick={() => onDeleteSession(s.id)}
                              >
                                <TrashIcon size={13} />
                              </button>
                            </div>
                          </>
                        )}
                      </div>
                    )
                  })}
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
            <ChartIcon size={15} />
            <span>Độ tin cậy & Kiểm định</span>
          </button>

          <div className="sidebar-bottom-row">
            <div
              className="engine-status"
              title={
                !health
                  ? 'Đang kết nối Backend FastAPI (:8000)'
                  : llmOnline
                    ? `LLM trực tuyến: ${health.services.llm.detail}`
                    : 'Đang chạy bộ phân tích quy tắc Offline — cấu hình LLM_BASE_URL trong .env để bật suy luận LLM đầy đủ'
              }
            >
              <span className={`status-dot ${!health ? 'dot-muted' : llmOnline ? 'dot-ok' : 'dot-warn'}`} />
              <span>
                {!health
                  ? 'Đang kết nối...'
                  : llmOnline
                    ? `AI Trực tuyến • ${health.services.llm.detail.split('/').pop()}`
                    : 'Tra cứu nhanh (chưa bật LLM)'}
              </span>
            </div>
            <button
              className="theme-toggle-btn"
              onClick={onToggleTheme}
              title={theme === 'light' ? 'Chuyển sang giao diện Tối' : 'Chuyển sang giao diện Sáng'}
            >
              {theme === 'light' ? <MoonIcon size={15} /> : <SunIcon size={15} />}
            </button>
          </div>
        </div>
      </aside>
    </>
  )
}
