import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './api'
import {
  ArrowRightIcon,
  BookIcon,
  CalendarIcon,
  CheckIcon,
  ChevronDownIcon,
  CopyIcon,
  DownloadIcon,
  EditIcon,
  MenuIcon,
  MicIcon,
  PanelLeftIcon,
  PanelRightIcon,
  PaperclipIcon,
  PlusIcon,
  PrinterIcon,
  RefreshIcon,
  ScaleIcon,
  SendUpIcon,
  ShieldCheckIcon,
  SparklesIcon,
  StopIcon,
  ThumbDownIcon,
  ThumbUpIcon,
  UserIcon,
} from './components/Icons'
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
import {
  buildContextualFollowups,
  downloadTextFile,
  exportMessageMarkdown,
  exportSessionMarkdown,
  formatDateVi,
  formatShortUnit,
  formatTimeVi,
  printConsultationMemo,
  renderRichLegalText,
} from './utils'

const FEEDBACK_REASONS = [
  'Sai điều luật / phiên bản',
  'Thiếu ngoại lệ bảo vệ',
  'Lập luận chưa sát tình huống',
  'Tính toán chưa chính xác',
]

const STORAGE_KEY = 'laodongai_sessions_v1'
const THEME_KEY = 'laodongai_theme_v1'

const THINKING_STEPS = [
  'Phân tích chủ thể, sự kiện và mốc thời gian hiệu lực',
  'Truy xuất điều khoản pháp luật lao động áp dụng',
  'Rà soát điều kiện bắt buộc & ngoại lệ bảo vệ đặc biệt',
  'Tổng hợp luận cứ pháp lý và dẫn chiếu nguồn gốc',
]

const STARTER_PROMPTS = [
  {
    category: 'Chấm dứt HĐLĐ • Bảo vệ đặc biệt',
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
    category: 'Nghỉ thai sản • Hiệu lực 01/07/2026',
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

type SpeechRecognitionLike = {
  lang: string
  continuous: boolean
  interimResults: boolean
  onresult: ((ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null
  onerror: (() => void) | null
  onend: (() => void) | null
  start: () => void
  stop: () => void
}

function getSpeechCtor(): (new () => SpeechRecognitionLike) | null {
  const w = window as unknown as {
    SpeechRecognition?: new () => SpeechRecognitionLike
    webkitSpeechRecognition?: new () => SpeechRecognitionLike
  }
  return w.SpeechRecognition || w.webkitSpeechRecognition || null
}

function todayIso(): string {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function createEmptySession(): ConsultationSession {
  return {
    id: `sess_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
    title: 'Phiên tư vấn mới',
    updatedAt: new Date().toISOString(),
    actorRole: 'auto',
    eventDate: '',
    pinned: false,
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

function loadInitialTheme(): 'light' | 'dark' {
  try {
    const t = localStorage.getItem(THEME_KEY)
    if (t === 'dark' || t === 'light') return t
  } catch {
    /* ignore */
  }
  return 'light'
}

export function App() {
  const [activeView, setActiveView] = useState<'assistant' | 'library' | 'research'>('assistant')
  const [theme, setTheme] = useState<'light' | 'dark'>(loadInitialTheme)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [inspectorOpen, setInspectorOpen] = useState(false)

  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [bench, setBench] = useState<BenchmarkResultsResponse | null>(null)

  const [sessions, setSessions] = useState<ConsultationSession[]>(loadInitialSessions)
  const [activeSessionId, setActiveSessionId] = useState<string>(() => loadInitialSessions()[0].id)
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [thinkingStep, setThinkingStep] = useState(0)
  const [elapsedSec, setElapsedSec] = useState(0)
  const [error, setError] = useState<string | null>(null)

  const [selectedResponse, setSelectedResponse] = useState<QueryResponse | null>(null)
  const [activeArticle, setActiveArticle] = useState<ArticleDetailResponse | null>(null)
  const [articleLoading, setArticleLoading] = useState(false)
  const [copiedId, setCopiedId] = useState<string | null>(null)
  const [toast, setToast] = useState<string | null>(null)

  // Sửa tin nhắn trực tiếp
  const [editingMsgId, setEditingMsgId] = useState<string | null>(null)
  const [editingDraft, setEditingDraft] = useState('')

  // Đổi tên phiên ngay trên header
  const [editingHeaderTitle, setEditingHeaderTitle] = useState(false)
  const [headerTitleDraft, setHeaderTitleDraft] = useState('')

  // Nút cuộn xuống cuối khi đọc lịch sử
  const [showScrollBtn, setShowScrollBtn] = useState(false)

  // Nhập giọng nói tiếng Việt
  const [listening, setListening] = useState(false)
  const speechRef = useRef<SpeechRecognitionLike | null>(null)
  const speechSupported = typeof window !== 'undefined' && getSpeechCtor() !== null

  // Tùy chọn chuyên gia, chế độ suy luận (Tiêu chuẩn vs Chuyên sâu) & PII Shield (P9.4)
  const [compareNaive, setCompareNaive] = useState(false)
  const [useLlm, setUseLlm] = useState(true)
  const [reasoningMode, setReasoningMode] = useState<'fast' | 'deep'>('fast')
  const [maskPii, setMaskPii] = useState(false)

  // Trạng thái Streaming SSE thật (P9.2) & Tải tệp rà soát hợp đồng (P9.1) & Góp ý chi tiết (P9.3)
  const [streamStageLabel, setStreamStageLabel] = useState<string>('')
  const [streamingText, setStreamingText] = useState<string>('')
  const [feedbackOpenMsgId, setFeedbackOpenMsgId] = useState<string | null>(null)
  const [uploadingDoc, setUploadingDoc] = useState(false)

  const scrollRef = useRef<HTMLDivElement | null>(null)
  const endRef = useRef<HTMLDivElement | null>(null)
  const textareaRef = useRef<HTMLTextAreaElement | null>(null)
  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const abortRef = useRef<AbortController | null>(null)
  const toastTimerRef = useRef<number | null>(null)

  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0]

  const notify = useCallback((msg: string) => {
    setToast(msg)
    if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current)
    toastTimerRef.current = window.setTimeout(() => setToast(null), 2300)
  }, [])

  // Đồng bộ theme sáng / tối
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem(THEME_KEY, theme)
    } catch {
      /* ignore */
    }
  }, [theme])

  // Lưu lịch sử phiên vào localStorage
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions.slice(0, 30)))
    } catch {
      /* ignore quota */
    }
  }, [sessions])

  // Tải trạng thái hệ thống, kết quả kiểm định & hợp nhất phiên từ SQLite server (P9.3)
  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth(null))
    api.benchmarkResults().then(setBench).catch(() => {})
    api
      .listSessions()
      .then((remote) => {
        if (!remote || remote.length === 0) return
        setSessions((prev) => {
          const map = new Map<string, ConsultationSession>()
          for (const s of prev) map.set(s.id, s)
          for (const rs of remote) {
            const existing = map.get(rs.id)
            if (!existing || new Date(rs.updatedAt).getTime() > new Date(existing.updatedAt).getTime()) {
              map.set(rs.id, rs)
            }
          }
          return Array.from(map.values()).sort(
            (a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime(),
          )
        })
      })
      .catch(() => {})
  }, [])

  // Tự động đồng bộ phiên đang hoạt động (có tin nhắn) về SQLite backend (P9.3)
  useEffect(() => {
    if (!activeSession || activeSession.messages.length === 0) return
    const timer = window.setTimeout(() => {
      api.saveSession(activeSession).catch(() => {})
    }, 650)
    return () => window.clearTimeout(timer)
  }, [activeSession])

  // Đồng bộ hồ sơ thẩm định khi chuyển phiên
  useEffect(() => {
    const lastAssistant = [...(activeSession?.messages || [])]
      .reverse()
      .find((m) => m.role === 'assistant' && m.response)
    setSelectedResponse(lastAssistant?.response || null)
    setActiveArticle(null)
    setEditingMsgId(null)
    setEditingHeaderTitle(false)
    if (!lastAssistant) {
      setInspectorOpen(false)
    }
  }, [activeSessionId])

  // Tự động giãn chiều cao ô nhập liệu
  useEffect(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 180)}px`
  }, [draft])

  // Bộ đếm thời gian xử lý thực khi đang streaming SSE
  useEffect(() => {
    if (!sending) {
      setThinkingStep(0)
      setElapsedSec(0)
      setStreamStageLabel('')
      setStreamingText('')
      return
    }
    const start = Date.now()
    const timer = window.setInterval(() => {
      setElapsedSec((Date.now() - start) / 1000)
    }, 120)
    return () => window.clearInterval(timer)
  }, [sending])

  // Tự động cuộn khi có tin nhắn mới
  useEffect(() => {
    if (!showScrollBtn) {
      endRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [activeSession?.messages.length, sending])

  // Phím tắt toàn cục: Ctrl+K (phiên mới), Ctrl+/ (bật tắt thẩm định), Esc
  const handleNewSession = useCallback(() => {
    if (sending) abortRef.current?.abort()
    const fresh = createEmptySession()
    setSessions((prev) => [fresh, ...prev])
    setActiveSessionId(fresh.id)
    setActiveView('assistant')
    setSelectedResponse(null)
    setActiveArticle(null)
    setInspectorOpen(false)
    setDraft('')
    setError(null)
    setTimeout(() => textareaRef.current?.focus(), 40)
  }, [sending])

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        handleNewSession()
      } else if ((e.ctrlKey || e.metaKey) && e.key === '/') {
        e.preventDefault()
        setInspectorOpen((v) => !v)
      } else if (e.key === 'Escape') {
        if (editingMsgId) setEditingMsgId(null)
        else if (activeArticle) setActiveArticle(null)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [handleNewSession, editingMsgId, activeArticle])

  function updateSessionById(id: string, updater: (s: ConsultationSession) => ConsultationSession) {
    setSessions((prev) => prev.map((s) => (s.id === id ? updater(s) : s)))
  }

  function updateActiveSession(updater: (s: ConsultationSession) => ConsultationSession) {
    updateSessionById(activeSession.id, updater)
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
    api.deleteSession(id).catch(() => {})
    notify('Đã xóa phiên tư vấn')
  }

  function handleRenameSession(id: string, newTitle: string) {
    updateSessionById(id, (s) => ({ ...s, title: newTitle }))
  }

  function handleTogglePinSession(id: string) {
    const target = sessions.find((s) => s.id === id)
    updateSessionById(id, (s) => ({ ...s, pinned: !s.pinned }))
    notify(target?.pinned ? 'Đã bỏ ghim phiên tư vấn' : 'Đã ghim lên đầu danh sách')
  }

  function handleScroll() {
    const el = scrollRef.current
    if (!el) return
    const distFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight
    setShowScrollBtn(distFromBottom > 140)
  }

  function scrollToBottom() {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
    setShowScrollBtn(false)
  }

  function stopGenerating() {
    abortRef.current?.abort()
    abortRef.current = null
    setSending(false)
    notify('Đã dừng tạo câu trả lời')
  }

  async function executeQuery(
    text: string,
    baseMessages: ChatMessage[],
    options?: {
      actorRole?: ConsultationSession['actorRole']
      eventDate?: string
      editedAt?: string
    },
  ) {
    const roleToUse = options?.actorRole ?? activeSession.actorRole
    const dateToUse = options?.eventDate !== undefined ? options.eventDate : activeSession.eventDate

    const userMsg: ChatMessage = {
      id: `msg_${Date.now()}_u`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
      editedAt: options?.editedAt,
    }

    const historyPayload = baseMessages.map((m) => ({
      role: m.role,
      content: m.content,
    }))

    const targetSessionId = activeSession.id
    const controller = new AbortController()
    abortRef.current = controller

    setError(null)
    setSending(true)
    setActiveArticle(null)
    setShowScrollBtn(false)

    updateSessionById(targetSessionId, (s) => ({
      ...s,
      title:
        baseMessages.length === 0
          ? text.slice(0, 54) + (text.length > 54 ? '…' : '')
          : s.title,
      actorRole: roleToUse,
      eventDate: dateToUse,
      updatedAt: new Date().toISOString(),
      messages: [...baseMessages, userMsg],
    }))

    try {
      setThinkingStep(0)
      setStreamStageLabel(THINKING_STEPS[0])
      setStreamingText('')

      const resp = await api.queryStream(
        {
          query: text,
          actor_role: roleToUse,
          event_date: dateToUse || null,
          conversation_history: historyPayload,
          compare_naive: compareNaive,
          use_llm: useLlm,
          reasoning_mode: reasoningMode,
          mask_pii: maskPii,
        },
        {
          onStage: (st) => {
            setThinkingStep(Math.max(0, Math.min(3, (st.step || 1) - 1)))
            if (st.label) setStreamStageLabel(st.label)
          },
          onToken: (chunk) => {
            setStreamingText((prev) => prev + chunk)
          },
        },
        controller.signal,
      )

      const botMsg: ChatMessage = {
        id: `msg_${Date.now()}_a`,
        role: 'assistant',
        content: resp.answer_text,
        timestamp: new Date().toISOString(),
        response: resp,
      }

      updateSessionById(targetSessionId, (s) => ({
        ...s,
        updatedAt: new Date().toISOString(),
        messages: [...baseMessages, userMsg, botMsg],
      }))
      setSelectedResponse(resp)
      if (window.innerWidth >= 1280) {
        setInspectorOpen(true)
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') {
        return
      }
      setError(
        err instanceof Error
          ? err.message
          : 'Không thể kết nối máy chủ phân tích pháp lý. Vui lòng kiểm tra Backend FastAPI (:8000).',
      )
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null
      }
      setSending(false)
    }
  }

  async function sendMessage(
    customText?: string,
    overrideMeta?: { actorRole?: ConsultationSession['actorRole']; eventDate?: string },
  ) {
    const text = (customText ?? draft).trim()
    if (!text || sending) return
    if (customText === undefined) setDraft('')
    await executeQuery(text, activeSession.messages, overrideMeta)
  }

  async function handleSaveEditedMessage(msgIndex: number) {
    const text = editingDraft.trim()
    if (!text || sending) return
    setEditingMsgId(null)
    const priorMessages = activeSession.messages.slice(0, msgIndex)
    await executeQuery(text, priorMessages, { editedAt: new Date().toISOString() })
  }

  async function handleRegenerate(assistantIndex: number) {
    if (sending) return
    // Tìm tin nhắn user ngay trước câu trả lời này
    let userIdx = assistantIndex - 1
    while (userIdx >= 0 && activeSession.messages[userIdx].role !== 'user') {
      userIdx--
    }
    if (userIdx < 0) return
    const userMsg = activeSession.messages[userIdx]
    const priorMessages = activeSession.messages.slice(0, userIdx)
    await executeQuery(userMsg.content, priorMessages)
  }

  function handleFeedback(msg: ChatMessage, idx: number, val: 'up' | 'down', reason?: string) {
    const prevUser =
      idx > 0 && activeSession.messages[idx - 1]?.role === 'user'
        ? activeSession.messages[idx - 1].content
        : msg.response?.query || msg.documentAudit?.filename || 'Phiên tư vấn'

    updateActiveSession((s) => ({
      ...s,
      messages: s.messages.map((m) =>
        m.id === msg.id ? { ...m, feedback: val, feedbackReason: reason } : m,
      ),
    }))

    if (val === 'down' && !reason) {
      setFeedbackOpenMsgId((cur) => (cur === msg.id ? null : msg.id))
      return
    }
    setFeedbackOpenMsgId(null)

    api
      .submitFeedback({
        session_id: activeSession.id,
        message_id: msg.id,
        query_text: prevUser,
        verdict: msg.response?.predicted_verdict || msg.documentAudit?.overall_risk,
        rating: val,
        reason,
      })
      .catch(() => {})

    notify(
      val === 'up'
        ? 'Cảm ơn đánh giá hữu ích (đã lưu vào hệ thống)'
        : `Đã lưu góp ý "${reason || 'Cần cải thiện'}" để nâng cấp độ chính xác`,
    )
  }

  async function handleDocumentUpload(file: File) {
    if (sending || uploadingDoc) return
    const targetSessionId = activeSession.id
    const baseMessages = activeSession.messages
    const dateToUse = activeSession.eventDate || '2026-05-10'
    const userMsg: ChatMessage = {
      id: `msg_${Date.now()}_doc_u`,
      role: 'user',
      content: `📎 Đính kèm tài liệu rà soát rủi ro pháp lý: **${file.name}** (${(file.size / 1024).toFixed(1)} KB, mốc đối chiếu ${formatDateVi(dateToUse)})`,
      timestamp: new Date().toISOString(),
    }

    setError(null)
    setUploadingDoc(true)
    setSending(true)
    setStreamStageLabel(`Đang đọc & rà soát điều khoản rủi ro trong ${file.name}...`)
    updateSessionById(targetSessionId, (s) => ({
      ...s,
      title: baseMessages.length === 0 ? `Rà soát: ${file.name.slice(0, 40)}` : s.title,
      updatedAt: new Date().toISOString(),
      messages: [...baseMessages, userMsg],
    }))

    try {
      const audit = await api.analyzeDocument(file, {
        eventDate: dateToUse,
        maskPii: true,
        useLlm,
      })
      const botMsg: ChatMessage = {
        id: `msg_${Date.now()}_doc_a`,
        role: 'assistant',
        content: audit.detailed_review,
        timestamp: new Date().toISOString(),
        documentAudit: audit,
      }
      updateSessionById(targetSessionId, (s) => ({
        ...s,
        updatedAt: new Date().toISOString(),
        messages: [...baseMessages, userMsg, botMsg],
      }))
      notify(`Đã hoàn tất rà soát ${audit.filename} (${audit.findings.length} lưu ý rủi ro)`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Không thể phân tích tệp tài liệu tải lên.')
    } finally {
      setUploadingDoc(false)
      setSending(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  function toggleVoiceInput() {
    if (listening) {
      speechRef.current?.stop()
      setListening(false)
      return
    }
    const Ctor = getSpeechCtor()
    if (!Ctor) {
      notify('Trình duyệt hiện tại chưa hỗ trợ nhập giọng nói')
      return
    }
    const rec = new Ctor()
    rec.lang = 'vi-VN'
    rec.continuous = false
    rec.interimResults = false
    rec.onresult = (ev) => {
      const chunks: string[] = []
      for (let i = 0; i < ev.results.length; i++) {
        chunks.push(ev.results[i][0]?.transcript || '')
      }
      const spoken = chunks.join(' ').trim()
      if (spoken) {
        setDraft((prev) => (prev ? `${prev} ${spoken}` : spoken))
        textareaRef.current?.focus()
      }
    }
    rec.onerror = () => {
      setListening(false)
      notify('Không thể thu âm giọng nói — kiểm tra quyền micro')
    }
    rec.onend = () => setListening(false)
    speechRef.current = rec
    setListening(true)
    rec.start()
  }

  async function openArticle(unitId: string) {
    setInspectorOpen(true)
    setArticleLoading(true)
    try {
      const detail = await api.article(unitId)
      setActiveArticle(detail)
    } catch {
      notify('Không tải được nội dung điều luật')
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
    setInspectorOpen(false)
    setDraft(
      `Giải thích chi tiết điều kiện áp dụng, ngoại lệ và lưu ý thực tế của Điều ${article.article_number} (${article.doc_title})?`,
    )
    setTimeout(() => textareaRef.current?.focus(), 60)
  }

  function prefillClarification(question: string) {
    const clean = question.replace(/[?？]+$/, '').trim()
    setDraft((prev) => {
      const prefix = `Bổ sung thông tin (${clean}): `
      return prev ? `${prev}\n${prefix}` : prefix
    })
    textareaRef.current?.focus()
  }

  function copyText(id: string, text: string, label = 'Đã sao chép nội dung') {
    navigator.clipboard?.writeText(text)
    setCopiedId(id)
    notify(label)
    setTimeout(() => setCopiedId(null), 1800)
  }

  function copyAssistantAnswer(msg: ChatMessage) {
    const cits = (msg.response?.citations || []).map((c) => `- ${c.display_label}`).join('\n')
    const full = `${msg.content}${cits ? `\n\nCăn cứ pháp lý:\n${cits}` : ''}`
    copyText(msg.id, full, 'Đã sao chép câu trả lời kèm căn cứ')
  }

  function handleExportMessage(msg: ChatMessage, idx: number) {
    const prevUser = idx > 0 && activeSession.messages[idx - 1]?.role === 'user'
      ? activeSession.messages[idx - 1].content
      : undefined
    const md = exportMessageMarkdown(msg, prevUser)
    downloadTextFile(`bien-ban-tham-dinh-${todayIso()}.md`, md)
    notify('Đã tải biên bản thẩm định (.md)')
  }

  function handleExportSession() {
    const md = exportSessionMarkdown(activeSession)
    downloadTextFile(`phien-tu-van-${todayIso()}.md`, md)
    notify('Đã xuất toàn bộ phiên tư vấn (.md)')
  }

  const lastMessageIndex = activeSession.messages.length - 1
  const inspectorBadgeCount = selectedResponse
    ? selectedResponse.conditions.length + selectedResponse.exceptions.length + selectedResponse.citations.length
    : 0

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
        onRenameSession={handleRenameSession}
        onTogglePinSession={handleTogglePinSession}
        health={health}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed((v) => !v)}
        mobileOpen={mobileMenuOpen}
        onCloseMobile={() => setMobileMenuOpen(false)}
        theme={theme}
        onToggleTheme={() => setTheme((t) => (t === 'light' ? 'dark' : 'light'))}
      />

      <div className="platform-main">
        {activeView === 'assistant' && (
          <div className={`assistant-workspace ${inspectorOpen ? 'with-inspector' : ''}`}>
            <section className="chat-column">
              <header className="chat-header">
                <div className="chat-header-left">
                  <button
                    className="icon-btn mobile-only"
                    title="Mở menu"
                    onClick={() => setMobileMenuOpen(true)}
                  >
                    <MenuIcon size={18} />
                  </button>
                  {sidebarCollapsed && (
                    <button
                      className="icon-btn desktop-only"
                      title="Mở thanh bên"
                      onClick={() => setSidebarCollapsed(false)}
                    >
                      <PanelLeftIcon size={18} />
                    </button>
                  )}

                  {editingHeaderTitle ? (
                    <input
                      className="header-title-input"
                      autoFocus
                      value={headerTitleDraft}
                      onChange={(e) => setHeaderTitleDraft(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          if (headerTitleDraft.trim()) {
                            handleRenameSession(activeSession.id, headerTitleDraft.trim())
                          }
                          setEditingHeaderTitle(false)
                        }
                        if (e.key === 'Escape') setEditingHeaderTitle(false)
                      }}
                      onBlur={() => {
                        if (headerTitleDraft.trim()) {
                          handleRenameSession(activeSession.id, headerTitleDraft.trim())
                        }
                        setEditingHeaderTitle(false)
                      }}
                    />
                  ) : (
                    <button
                      className="chat-title-btn"
                      title="Bấm để đổi tên phiên tư vấn"
                      onClick={() => {
                        setHeaderTitleDraft(activeSession.title)
                        setEditingHeaderTitle(true)
                      }}
                    >
                      <span className="chat-title">{activeSession.title}</span>
                      <EditIcon size={13} className="title-edit-hint" />
                    </button>
                  )}
                </div>

                <div className="chat-header-right">
                  {activeSession.messages.length > 0 && (
                    <button
                      className="header-pill-btn"
                      title="Xuất toàn bộ cuộc trò chuyện (.md)"
                      onClick={handleExportSession}
                    >
                      <DownloadIcon size={14} />
                      <span className="hide-sm">Xuất biên bản</span>
                    </button>
                  )}
                  <button
                    className="header-pill-btn mobile-only"
                    title="Phiên mới"
                    onClick={handleNewSession}
                  >
                    <PlusIcon size={14} />
                  </button>
                  <button
                    className={`header-pill-btn inspector-toggle ${inspectorOpen ? 'active' : ''}`}
                    title="Bật/tắt Hồ sơ thẩm định (Ctrl+/)"
                    onClick={() => setInspectorOpen((v) => !v)}
                  >
                    <PanelRightIcon size={15} />
                    <span className="hide-sm">Hồ sơ thẩm định</span>
                    {inspectorBadgeCount > 0 && <span className="pill-badge">{inspectorBadgeCount}</span>}
                  </button>
                </div>
              </header>

              <div className="chat-scroll-wrap">
                <div className="chat-scroll" ref={scrollRef} onScroll={handleScroll}>
                  {activeSession.messages.length === 0 ? (
                    <div className="welcome-wrap">
                      <div className="welcome-logo-badge">
                        <ScaleIcon size={22} />
                      </div>
                      <h1 className="welcome-title">
                        Chào bạn, LaoĐộngAI có thể hỗ trợ tình huống lao động nào?
                      </h1>
                      <p className="welcome-desc">
                        Đặt câu hỏi tự nhiên như khi trao đổi cùng luật sư — hệ thống sẽ đối chiếu điều kiện bắt buộc,
                        ngoại lệ bảo vệ đặc biệt và văn bản pháp luật đang có hiệu lực tại mốc thời gian của bạn.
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
                            <div className="starter-top">
                              <span className="starter-cat">{sp.category}</span>
                              <ArrowRightIcon size={14} className="starter-arrow" />
                            </div>
                            <div className="starter-title">{sp.title}</div>
                            <div className="starter-preview">{sp.query.slice(0, 92)}…</div>
                          </button>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div className="messages-list">
                      {activeSession.messages.map((msg, idx) =>
                        msg.role === 'user' ? (
                          <div key={msg.id} className="msg-row msg-user">
                            <div className="user-msg-col">
                              {editingMsgId === msg.id ? (
                                <div className="inline-edit-box">
                                  <textarea
                                    className="inline-edit-textarea"
                                    autoFocus
                                    rows={3}
                                    value={editingDraft}
                                    onChange={(e) => setEditingDraft(e.target.value)}
                                    onKeyDown={(e) => {
                                      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                                        e.preventDefault()
                                        handleSaveEditedMessage(idx)
                                      }
                                      if (e.key === 'Escape') setEditingMsgId(null)
                                    }}
                                  />
                                  <div className="inline-edit-actions">
                                    <button className="ghost-btn" onClick={() => setEditingMsgId(null)}>
                                      Hủy
                                    </button>
                                    <button
                                      className="primary-btn"
                                      disabled={!editingDraft.trim() || sending}
                                      onClick={() => handleSaveEditedMessage(idx)}
                                    >
                                      Lưu & gửi lại
                                    </button>
                                  </div>
                                </div>
                              ) : (
                                <>
                                  <div className="user-bubble">{msg.content}</div>
                                  <div className="user-msg-meta">
                                    <span className="msg-time">
                                      {formatTimeVi(msg.timestamp)}
                                      {msg.editedAt ? ' • đã sửa' : ''}
                                    </span>
                                    <div className="hover-actions">
                                      <button
                                        className="mini-icon-action"
                                        title="Sao chép câu hỏi"
                                        onClick={() => copyText(msg.id, msg.content, 'Đã sao chép câu hỏi')}
                                      >
                                        {copiedId === msg.id ? <CheckIcon size={13} /> : <CopyIcon size={13} />}
                                      </button>
                                      <button
                                        className="mini-icon-action"
                                        title="Sửa câu hỏi & gửi lại"
                                        disabled={sending}
                                        onClick={() => {
                                          setEditingMsgId(msg.id)
                                          setEditingDraft(msg.content)
                                        }}
                                      >
                                        <EditIcon size={13} />
                                      </button>
                                    </div>
                                  </div>
                                </>
                              )}
                            </div>
                            <div className="msg-avatar avatar-user" aria-hidden="true">
                              <UserIcon size={15} />
                            </div>
                          </div>
                        ) : (
                          <div
                            key={msg.id}
                            className={`msg-row msg-assistant ${
                              selectedResponse && msg.response === selectedResponse ? 'selected' : ''
                            }`}
                          >
                            <div className="msg-avatar avatar-bot" aria-hidden="true">
                              <ScaleIcon size={15} />
                            </div>

                            <div className="assistant-col">
                              <div className="assistant-meta-bar">
                                <strong className="assistant-name">LaoĐộngAI</strong>
                                <span className="msg-time">{formatTimeVi(msg.timestamp)}</span>
                                {msg.response && (
                                  <>
                                    <span
                                      className={`mode-chip ${
                                        msg.response.mode === 'live_llm' ? 'mode-live' : 'mode-offline'
                                      }`}
                                      title={
                                        msg.response.mode === 'live_llm'
                                          ? `Suy luận bằng ${msg.response.model_used || 'LLM'}${msg.response.semantic_search_used ? ' + Semantic Search' : ''}`
                                          : 'Đang chạy bộ kiểm chứng quy tắc nội bộ (chưa kết nối LLM trong .env)'
                                      }
                                    >
                                      {msg.response.mode === 'live_llm'
                                        ? msg.response.model_used || 'AI LLM'
                                        : 'Chế độ Offline'}
                                    </span>
                                    <span className="latency-chip">
                                      {msg.response.latency_sec.toFixed(1)}s • Mốc {formatDateVi(msg.response.event_date)}
                                    </span>
                                    {msg.response.pii_masked_count ? (
                                      <span
                                        className="pii-badge"
                                        title="Thông tin cá nhân nhạy cảm đã được ẩn danh cục bộ trước khi gửi lên Cloud LLM"
                                      >
                                        <ShieldCheckIcon size={11} /> Ẩn danh {msg.response.pii_masked_count} PII
                                      </span>
                                    ) : null}
                                  </>
                                )}
                                {msg.documentAudit && (
                                  <>
                                    <span className="mode-chip mode-live">Rà soát Tài liệu</span>
                                    <span className="latency-chip">
                                      {msg.documentAudit.latency_sec.toFixed(1)}s • {msg.documentAudit.file_type.toUpperCase()}
                                    </span>
                                    {msg.documentAudit.pii_masked_count > 0 && (
                                      <span className="pii-badge">
                                        <ShieldCheckIcon size={11} /> Ẩn danh {msg.documentAudit.pii_masked_count} PII
                                      </span>
                                    )}
                                  </>
                                )}
                              </div>

                              <div
                                className="assistant-card"
                                onClick={() => {
                                  if (msg.response) {
                                    setSelectedResponse(msg.response)
                                    setActiveArticle(null)
                                  }
                                }}
                              >
                                {msg.response && (
                                  <div className={`verdict-strip verdict-${msg.response.predicted_verdict}`}>
                                    <span className="verdict-dot" />
                                    <span className="verdict-text">{msg.response.verdict_label_vi}</span>
                                    {msg.response.comparison_date && (
                                      <span className="verdict-date">
                                        {formatDateVi(msg.response.event_date)} vs{' '}
                                        {formatDateVi(msg.response.comparison_date)}
                                      </span>
                                    )}
                                  </div>
                                )}

                                {msg.documentAudit && (
                                  <>
                                    <div
                                      className={`verdict-strip verdict-${
                                        msg.documentAudit.overall_risk === 'HIGH'
                                          ? 'ILLEGAL'
                                          : msg.documentAudit.overall_risk === 'MEDIUM'
                                            ? 'CONDITIONAL_NEED_INFO'
                                            : 'LEGAL'
                                      }`}
                                    >
                                      <span className="verdict-dot" />
                                      <span className="verdict-text">
                                        {msg.documentAudit.doc_kind.toUpperCase()} —{' '}
                                        {msg.documentAudit.overall_risk === 'HIGH'
                                          ? 'PHÁT HIỆN RỦI RO PHÁP LÝ CAO'
                                          : msg.documentAudit.overall_risk === 'MEDIUM'
                                            ? 'CÓ ĐIỀU KHOẢN CẦN LƯU Ý'
                                            : 'CHƯA PHÁT HIỆN ĐIỀU KHOẢN CẤM HIỂN NHIÊN'}
                                      </span>
                                    </div>
                                    {Object.keys(msg.documentAudit.extracted_fields).length > 0 && (
                                      <div className="audit-fields-grid">
                                        {Object.entries(msg.documentAudit.extracted_fields).map(([k, v]) => (
                                          <div key={k} className="audit-field-chip">
                                            <span>{k}:</span> <strong>{v}</strong>
                                          </div>
                                        ))}
                                      </div>
                                    )}
                                  </>
                                )}

                                <div className="assistant-prose">{renderRichLegalText(msg.content)}</div>

                                {msg.documentAudit && msg.documentAudit.findings.length > 0 && (
                                  <div className="audit-findings-box">
                                    <div className="calc-box-title">
                                      <ShieldCheckIcon size={13} /> Chi tiết {msg.documentAudit.findings.length} điều khoản rủi ro cần chỉnh sửa
                                    </div>
                                    {msg.documentAudit.findings.map((f) => (
                                      <div key={f.finding_id} className={`audit-finding sev-${f.severity}`}>
                                        <div className="audit-finding-head">
                                          <span className={`sev-pill sev-${f.severity}`}>{f.severity}</span>
                                          <strong>{f.title}</strong>
                                        </div>
                                        <div className="audit-excerpt">“{f.excerpt}”</div>
                                        <div className="audit-explain">{f.explanation}</div>
                                        <div className="audit-rec">
                                          <strong>Khuyến nghị:</strong> {f.recommendation}
                                        </div>
                                        <button
                                          className="cit-chip"
                                          onClick={(e) => {
                                            e.stopPropagation()
                                            openArticle(f.citation_unit_id)
                                          }}
                                        >
                                          <BookIcon size={12} /> {f.legal_basis}
                                        </button>
                                      </div>
                                    ))}
                                  </div>
                                )}

                                {msg.response?.calculations && msg.response.calculations.length > 0 && (
                                  <div className="calc-box">
                                    <div className="calc-box-title">
                                      <SparklesIcon size={13} /> Kết quả tính toán pháp lý tất định (đã kiểm chứng)
                                    </div>
                                    {msg.response.calculations.map((cal, cIdx) => (
                                      <div key={cIdx} className="calc-item">
                                        <div className="calc-item-head">
                                          <strong>{cal.title}</strong>
                                          <span className="calc-basis">{cal.legal_basis}</span>
                                        </div>
                                        <div className="calc-item-body">{renderRichLegalText(cal.summary_vi)}</div>
                                      </div>
                                    ))}
                                  </div>
                                )}

                                {msg.response && msg.response.missing_info_questions.length > 0 && (
                                  <div className="followup-box">
                                    <div className="followup-title">
                                      Bấm để bổ sung nhanh tình tiết còn thiếu:
                                    </div>
                                    <div className="clarify-chips">
                                      {msg.response.missing_info_questions.map((q, qIdx) => (
                                        <button
                                          key={qIdx}
                                          className="clarify-chip"
                                          onClick={(e) => {
                                            e.stopPropagation()
                                            prefillClarification(q)
                                          }}
                                        >
                                          <PlusIcon size={12} /> {q}
                                        </button>
                                      ))}
                                    </div>
                                  </div>
                                )}

                                {msg.response && msg.response.citations.length > 0 && (
                                  <div className="inline-cits">
                                    {msg.response.citations.slice(0, 6).map((cit) => (
                                      <button
                                        key={cit.unit_id}
                                        className="cit-chip"
                                        onClick={(e) => {
                                          e.stopPropagation()
                                          setSelectedResponse(msg.response!)
                                          openArticle(cit.unit_id)
                                        }}
                                      >
                                        <BookIcon size={13} />
                                        <span>{cit.display_label || formatShortUnit(cit.unit_id)}</span>
                                      </button>
                                    ))}
                                  </div>
                                )}

                                {msg.response?.naive_comparison && (
                                  <div className="naive-compare-box">
                                    <strong>Đối chứng M1 Naive RAG:</strong>
                                    {msg.response.naive_comparison.temporal_warnings.map((w, wIdx) => (
                                      <div key={wIdx} className="naive-warn">
                                        • {w}
                                      </div>
                                    ))}
                                    <p>{msg.response.naive_comparison.answer_text}</p>
                                  </div>
                                )}

                                <div className="msg-actions" onClick={(e) => e.stopPropagation()}>
                                  <div className="msg-action-group">
                                    <button
                                      className="action-pill"
                                      title="Sao chép câu trả lời"
                                      onClick={() => copyAssistantAnswer(msg)}
                                    >
                                      {copiedId === msg.id ? <CheckIcon size={13} /> : <CopyIcon size={13} />}
                                      <span>{copiedId === msg.id ? 'Đã chép' : 'Sao chép'}</span>
                                    </button>
                                    <button
                                      className="action-pill"
                                      title="Phân tích lại câu trả lời này"
                                      disabled={sending}
                                      onClick={() => handleRegenerate(idx)}
                                    >
                                      <RefreshIcon size={13} />
                                      <span>Tạo lại</span>
                                    </button>
                                    <button
                                      className="action-pill"
                                      title="Tải biên bản thẩm định (.md)"
                                      onClick={() => handleExportMessage(msg, idx)}
                                    >
                                      <DownloadIcon size={13} />
                                      <span className="hide-sm">Tải .md</span>
                                    </button>
                                    <button
                                      className="action-pill"
                                      title="In hoặc xuất biên bản PDF chuẩn"
                                      onClick={() => {
                                        const prevUser =
                                          idx > 0 && activeSession.messages[idx - 1]?.role === 'user'
                                            ? activeSession.messages[idx - 1].content
                                            : undefined
                                        printConsultationMemo(msg, prevUser)
                                      }}
                                    >
                                      <PrinterIcon size={13} />
                                      <span className="hide-sm">In / PDF</span>
                                    </button>
                                    <button
                                      className={`action-icon-only ${msg.feedback === 'up' ? 'active-ok' : ''}`}
                                      title="Câu trả lời hữu ích"
                                      onClick={() => handleFeedback(msg, idx, 'up')}
                                    >
                                      <ThumbUpIcon size={14} />
                                    </button>
                                    <button
                                      className={`action-icon-only ${msg.feedback === 'down' ? 'active-err' : ''}`}
                                      title="Chưa chính xác / góp ý lỗi"
                                      onClick={() => handleFeedback(msg, idx, 'down')}
                                    >
                                      <ThumbDownIcon size={14} />
                                    </button>
                                  </div>

                                  {msg.response && (
                                    <button
                                      className="inspect-trigger-btn"
                                      onClick={() => {
                                        setSelectedResponse(msg.response!)
                                        setActiveArticle(null)
                                        setInspectorOpen(true)
                                      }}
                                    >
                                      <ShieldCheckIcon size={14} />
                                      <span>
                                        Thẩm định ({msg.response.conditions.length} ĐK •{' '}
                                        {msg.response.citations.length} luật)
                                      </span>
                                    </button>
                                  )}
                                </div>

                                {feedbackOpenMsgId === msg.id && (
                                  <div className="feedback-reason-bar" onClick={(e) => e.stopPropagation()}>
                                    <span>Chọn lý do cần cải thiện:</span>
                                    <div className="feedback-reason-pills">
                                      {FEEDBACK_REASONS.map((r) => (
                                        <button
                                          key={r}
                                          className="preset-pill"
                                          onClick={() => handleFeedback(msg, idx, 'down', r)}
                                        >
                                          {r}
                                        </button>
                                      ))}
                                    </div>
                                  </div>
                                )}
                              </div>

                              {/* Gợi ý câu hỏi tiếp theo cho câu trả lời gần nhất */}
                              {idx === lastMessageIndex && !sending && msg.response && (
                                <div className="next-suggestions">
                                  <div className="next-sug-label">
                                    <SparklesIcon size={13} /> Gợi ý hỏi tiếp
                                  </div>
                                  <div className="next-sug-list">
                                    {buildContextualFollowups(msg.response).map((q, sIdx) => (
                                      <button
                                        key={sIdx}
                                        className="next-sug-chip"
                                        onClick={() => sendMessage(q)}
                                      >
                                        <span>{q}</span>
                                        <ArrowRightIcon size={13} />
                                      </button>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        ),
                      )}

                      {sending && (
                        <div className="msg-row msg-assistant">
                          <div className="msg-avatar avatar-bot" aria-hidden="true">
                            <ScaleIcon size={15} />
                          </div>
                          <div className="assistant-col">
                            <div className="assistant-card thinking-card">
                              <div className="thinking-head">
                                <span className="pulse-dot" />
                                <strong>{streamStageLabel || 'LaoĐộngAI đang thẩm định tình huống…'}</strong>
                                <span className="thinking-timer">{elapsedSec.toFixed(1)}s</span>
                              </div>
                              <div className="thinking-steps">
                                {THINKING_STEPS.map((label, sIdx) => {
                                  const state =
                                    sIdx < thinkingStep
                                      ? 'done'
                                      : sIdx === thinkingStep
                                        ? 'active'
                                        : 'pending'
                                  return (
                                    <div key={sIdx} className={`thinking-step ${state}`}>
                                      <span className="step-indicator">
                                        {state === 'done' ? <CheckIcon size={11} /> : sIdx + 1}
                                      </span>
                                      <span>{label}</span>
                                    </div>
                                  )
                                })}
                              </div>
                              {streamingText && (
                                <div className="assistant-prose streaming-preview">
                                  {renderRichLegalText(streamingText)}
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      )}

                      {error && (
                        <div className="error-banner">
                          <div>{error}</div>
                          <button
                            className="ghost-btn"
                            onClick={() => {
                              const lastUser = [...activeSession.messages]
                                .reverse()
                                .find((m) => m.role === 'user')
                              if (lastUser) {
                                const idx = activeSession.messages.lastIndexOf(lastUser)
                                executeQuery(lastUser.content, activeSession.messages.slice(0, idx))
                              }
                            }}
                          >
                            Thử lại
                          </button>
                        </div>
                      )}

                      <div ref={endRef} />
                    </div>
                  )}
                </div>

                {showScrollBtn && (
                  <button className="scroll-bottom-btn" onClick={scrollToBottom} title="Cuộn xuống mới nhất">
                    <ChevronDownIcon size={16} />
                    <span>Mới nhất</span>
                  </button>
                )}
              </div>

              <div className="composer-wrap">
                <div className="composer-box">
                  <textarea
                    ref={textareaRef}
                    className="composer-input"
                    rows={1}
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault()
                        sendMessage()
                      }
                    }}
                    placeholder="Nhập câu hỏi pháp luật lao động hoặc bổ sung tình tiết..."
                  />

                  <div className="composer-toolbar">
                    <div className="composer-filters">
                      <label className="tool-chip" title="Góc độ tư vấn">
                        <UserIcon size={13} />
                        <select
                          value={activeSession.actorRole}
                          onChange={(e) =>
                            updateActiveSession((s) => ({
                              ...s,
                              actorRole: e.target.value as ConsultationSession['actorRole'],
                            }))
                          }
                        >
                          <option value="auto">Tư cách: Tự động</option>
                          <option value="employee">Người lao động</option>
                          <option value="employer">Doanh nghiệp</option>
                          <option value="both">Cả hai phía</option>
                        </select>
                      </label>

                      <label className="tool-chip" title="Mốc ngày xác định hiệu lực văn bản (để trống để tự nhận diện)">
                        <CalendarIcon size={13} />
                        <input
                          type="date"
                          value={activeSession.eventDate}
                          onChange={(e) =>
                            updateActiveSession((s) => ({ ...s, eventDate: e.target.value }))
                          }
                        />
                        {activeSession.eventDate && (
                          <button
                            type="button"
                            className="chip-clear-btn"
                            title="Tự nhận diện theo câu hỏi"
                            onClick={() => updateActiveSession((s) => ({ ...s, eventDate: '' }))}
                          >
                            ×
                          </button>
                        )}
                      </label>

                      <div className="mode-switch-group" title="Chọn tốc độ & độ sâu suy luận">
                        <button
                          type="button"
                          className={`preset-pill ${reasoningMode === 'fast' ? 'active' : ''}`}
                          onClick={() => setReasoningMode('fast')}
                        >
                          Tiêu chuẩn
                        </button>
                        <button
                          type="button"
                          className={`preset-pill ${reasoningMode === 'deep' ? 'active' : ''}`}
                          title="Ưu tiên gemini-3.8-flash cho ca đa điều khoản phức tạp (20 câu/ngày)"
                          onClick={() => setReasoningMode('deep')}
                        >
                          Chuyên sâu
                        </button>
                      </div>

                      <button
                        type="button"
                        className={`preset-pill pii-toggle-btn ${maskPii ? 'active' : ''}`}
                        title="Tự động ẩn danh CCCD, SĐT, email, họ tên ở máy cục bộ trước khi gửi lên Cloud LLM"
                        onClick={() => {
                          setMaskPii((v) => !v)
                          notify(!maskPii ? 'Đã bật Lớp ẩn danh PII bảo vệ thông tin cá nhân' : 'Đã tắt ẩn danh PII')
                        }}
                      >
                        <ShieldCheckIcon size={12} /> Ẩn danh PII
                      </button>

                      <input
                        ref={fileInputRef}
                        type="file"
                        accept=".pdf,.docx,.txt"
                        style={{ display: 'none' }}
                        onChange={(e) => {
                          const f = e.target.files?.[0]
                          if (f) handleDocumentUpload(f)
                        }}
                      />
                      <button
                        type="button"
                        className="preset-pill attach-doc-btn"
                        disabled={sending || uploadingDoc}
                        title="Tải lên Hợp đồng lao động hoặc Quyết định sa thải (.pdf, .docx, .txt) để rà soát rủi ro"
                        onClick={() => fileInputRef.current?.click()}
                      >
                        <PaperclipIcon size={12} /> Rà soát HĐ
                      </button>

                      <div className="date-presets hide-sm">
                        <button
                          type="button"
                          className={`preset-pill ${activeSession.eventDate === '' ? 'active' : ''}`}
                          onClick={() => updateActiveSession((s) => ({ ...s, eventDate: '' }))}
                        >
                          Tự động
                        </button>
                        <button
                          type="button"
                          className={`preset-pill ${activeSession.eventDate === '2025-10-15' ? 'active' : ''}`}
                          onClick={() => updateActiveSession((s) => ({ ...s, eventDate: '2025-10-15' }))}
                        >
                          Trước 2026
                        </button>
                        <button
                          type="button"
                          className={`preset-pill ${activeSession.eventDate === '2026-08-15' ? 'active' : ''}`}
                          onClick={() => updateActiveSession((s) => ({ ...s, eventDate: '2026-08-15' }))}
                        >
                          Từ 07/2026
                        </button>
                      </div>
                    </div>

                    <div className="composer-right-actions">
                      {draft.length > 0 && (
                        <span className="char-counter">{draft.length} ký tự</span>
                      )}
                      {speechSupported && (
                        <button
                          type="button"
                          className={`voice-btn ${listening ? 'recording' : ''}`}
                          title={listening ? 'Dừng ghi âm' : 'Nhập bằng giọng nói (Tiếng Việt)'}
                          onClick={toggleVoiceInput}
                        >
                          <MicIcon size={16} />
                        </button>
                      )}
                      {sending ? (
                        <button
                          type="button"
                          className="stop-btn"
                          title="Dừng tạo câu trả lời"
                          onClick={stopGenerating}
                        >
                          <StopIcon size={14} />
                          <span>Dừng</span>
                        </button>
                      ) : (
                        <button
                          type="button"
                          className="send-btn"
                          disabled={!draft.trim()}
                          title="Gửi câu hỏi (Enter)"
                          onClick={() => sendMessage()}
                        >
                          <SendUpIcon size={16} />
                        </button>
                      )}
                    </div>
                  </div>
                </div>
                <div className="composer-disclaimer">
                  Enter để gửi • Shift+Enter xuống dòng • Thông tin tổng hợp từ văn bản pháp luật chính thức mang tính
                  tham khảo, không thay thế ý kiến luật sư.
                </div>
              </div>
            </section>

            <InspectorPane
              open={inspectorOpen}
              onClose={() => setInspectorOpen(false)}
              response={selectedResponse}
              activeArticle={activeArticle}
              articleLoading={articleLoading}
              onOpenArticle={openArticle}
              onCloseArticle={() => setActiveArticle(null)}
              onAskAboutArticle={handleAskAboutArticle}
              onNotify={notify}
            />
          </div>
        )}

        {activeView === 'library' && (
          <div className="subpage-wrap">
            <div className={`subpage-mobile-bar ${sidebarCollapsed ? 'show-desktop' : ''}`}>
              <button className="icon-btn mobile-only" onClick={() => setMobileMenuOpen(true)}>
                <MenuIcon size={18} />
              </button>
              {sidebarCollapsed && (
                <button className="icon-btn desktop-only" onClick={() => setSidebarCollapsed(false)}>
                  <PanelLeftIcon size={18} />
                </button>
              )}
              <span>Kho Văn bản Luật</span>
            </div>
            <StatuteLibrary onAskAboutArticle={handleAskAboutArticle} />
          </div>
        )}

        {activeView === 'research' && (
          <div className="subpage-wrap">
            <div className={`subpage-mobile-bar ${sidebarCollapsed ? 'show-desktop' : ''}`}>
              <button className="icon-btn mobile-only" onClick={() => setMobileMenuOpen(true)}>
                <MenuIcon size={18} />
              </button>
              {sidebarCollapsed && (
                <button className="icon-btn desktop-only" onClick={() => setSidebarCollapsed(false)}>
                  <PanelLeftIcon size={18} />
                </button>
              )}
              <span>Độ tin cậy & Dữ liệu kiểm định</span>
            </div>
            <ResearchBenchmarks
              bench={bench}
              compareNaive={compareNaive}
              onToggleCompareNaive={setCompareNaive}
              useLlm={useLlm}
              onToggleUseLlm={setUseLlm}
            />
          </div>
        )}
      </div>

      {toast && (
        <div className="toast-pill" role="status" aria-live="polite">
          <CheckIcon size={14} />
          <span>{toast}</span>
        </div>
      )}
    </div>
  )
}

export default App
