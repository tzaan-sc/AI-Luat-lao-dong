import type {
  ArticleDetailResponse,
  ArticleSearchResponse,
  BenchmarkResultsResponse,
  ConsultationSession,
  DocumentAnalyzeResponse,
  DocumentSummaryItem,
  HealthResponse,
  QueryResponse,
  StreamStageEvent,
} from './types'

const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!resp.ok) {
    const msg = await resp.text()
    throw new Error(`HTTP ${resp.status}: ${msg}`)
  }
  return (await resp.json()) as T
}

export interface QueryPayload {
  query: string
  actor_role: string
  event_date: string | null
  conversation_history: { role: 'user' | 'assistant'; content: string }[]
  compare_naive: boolean
  use_llm: boolean
  reasoning_mode?: 'fast' | 'deep'
  mask_pii?: boolean
}

export interface ParsedSseEvent {
  event: string
  data: unknown
}

/** Tách các khung SSE hoàn chỉnh (`event: ...\ndata: ...\n\n`) từ bộ đệm text. */
export function parseSseFrames(buffer: string): { events: ParsedSseEvent[]; remainder: string } {
  const normalized = buffer.replace(/\r\n/g, '\n')
  const parts = normalized.split('\n\n')
  const remainder = parts.pop() ?? ''
  const events: ParsedSseEvent[] = []

  for (const frame of parts) {
    const lines = frame.split('\n')
    let evName = 'message'
    const dataLines: string[] = []
    for (const ln of lines) {
      if (ln.startsWith('event:')) evName = ln.slice(6).trim()
      else if (ln.startsWith('data:')) dataLines.push(ln.slice(5).trim())
    }
    if (dataLines.length === 0) continue
    const raw = dataLines.join('\n')
    try {
      events.push({ event: evName, data: JSON.parse(raw) })
    } catch {
      events.push({ event: evName, data: raw })
    }
  }
  return { events, remainder }
}

interface ServerSessionPayload {
  id: string
  title: string
  pinned: boolean
  createdAt: number
  updatedAt: number
  messages: ConsultationSession['messages']
}

export const api = {
  health: () => requestJson<HealthResponse>('/api/v1/health'),
  documents: () => requestJson<DocumentSummaryItem[]>('/api/v1/documents'),
  searchArticles: (params: {
    q?: string
    doc_code?: string
    event_date?: string
    level?: string
    limit?: number
  }) => {
    const sp = new URLSearchParams()
    if (params.q) sp.set('q', params.q)
    if (params.doc_code) sp.set('doc_code', params.doc_code)
    if (params.event_date) sp.set('event_date', params.event_date)
    if (params.level) sp.set('level', params.level)
    if (params.limit) sp.set('limit', String(params.limit))
    return requestJson<ArticleSearchResponse>(`/api/v1/articles?${sp.toString()}`)
  },
  article: (unitId: string) =>
    requestJson<ArticleDetailResponse>(`/api/v1/articles/${encodeURIComponent(unitId)}`),
  benchmarkResults: () => requestJson<BenchmarkResultsResponse>('/api/v1/benchmark-results'),
  query: (payload: QueryPayload, signal?: AbortSignal) =>
    requestJson<QueryResponse>('/api/v1/query', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal,
    }),

  /** P9.2: Gọi endpoint SSE streaming để nhận sự kiện 4 giai đoạn thật & dòng chữ từng đoạn. */
  queryStream: async (
    payload: QueryPayload,
    handlers: {
      onStage?: (stage: StreamStageEvent) => void
      onToken?: (chunk: string) => void
    },
    signal?: AbortSignal,
  ): Promise<QueryResponse> => {
    const resp = await fetch(`${API_BASE}/api/v1/query/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal,
    })
    if (!resp.ok) {
      const msg = await resp.text()
      throw new Error(`HTTP ${resp.status}: ${msg}`)
    }
    if (!resp.body) {
      return api.query(payload, signal)
    }

    const reader = resp.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let buffer = ''
    let finalResp: QueryResponse | null = null

    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const parsed = parseSseFrames(buffer)
      buffer = parsed.remainder
      for (const ev of parsed.events) {
        if (ev.event === 'stage' && ev.data && typeof ev.data === 'object') {
          handlers.onStage?.(ev.data as StreamStageEvent)
        } else if (ev.event === 'token' && ev.data && typeof ev.data === 'object') {
          const chunk = (ev.data as { chunk?: string }).chunk || ''
          if (chunk) handlers.onToken?.(chunk)
        } else if (ev.event === 'done' && ev.data && typeof ev.data === 'object') {
          finalResp = ev.data as QueryResponse
        }
      }
    }

    if (buffer.trim()) {
      const tail = parseSseFrames(`${buffer}\n\n`)
      for (const ev of tail.events) {
        if (ev.event === 'done' && ev.data && typeof ev.data === 'object') {
          finalResp = ev.data as QueryResponse
        }
      }
    }

    if (!finalResp) {
      throw new Error('Luồng phản hồi SSE kết thúc trước khi nhận đầy đủ hồ sơ thẩm định.')
    }
    return finalResp
  },

  /** P9.1: Tải lên và rà soát rủi ro Hợp đồng lao động / Quyết định (PDF, DOCX, TXT). */
  analyzeDocument: async (
    file: File,
    opts?: { eventDate?: string; maskPii?: boolean; useLlm?: boolean },
    signal?: AbortSignal,
  ): Promise<DocumentAnalyzeResponse> => {
    const fd = new FormData()
    fd.append('file', file)
    if (opts?.eventDate) fd.append('event_date', opts.eventDate)
    fd.append('mask_pii', String(opts?.maskPii ?? true))
    fd.append('use_llm', String(opts?.useLlm ?? true))

    const resp = await fetch(`${API_BASE}/api/v1/documents/analyze`, {
      method: 'POST',
      body: fd,
      signal,
    })
    if (!resp.ok) {
      let detail = `HTTP ${resp.status}`
      try {
        const j = (await resp.json()) as { detail?: string }
        if (j.detail) detail = j.detail
      } catch {
        detail = await resp.text()
      }
      throw new Error(detail)
    }
    return (await resp.json()) as DocumentAnalyzeResponse
  },

  /** P9.3: Đồng bộ phiên tư vấn với SQLite backend. */
  listSessions: async (): Promise<ConsultationSession[]> => {
    const rows = await requestJson<ServerSessionPayload[]>('/api/v1/sessions')
    return rows.map((r) => ({
      id: r.id,
      title: r.title,
      pinned: r.pinned,
      updatedAt: new Date(r.updatedAt).toISOString(),
      actorRole: 'auto',
      eventDate: '',
      messages: r.messages || [],
    }))
  },
  saveSession: (session: ConsultationSession) => {
    const ts = new Date(session.updatedAt).getTime() || Date.now()
    const payload: ServerSessionPayload = {
      id: session.id,
      title: session.title,
      pinned: Boolean(session.pinned),
      createdAt: ts,
      updatedAt: ts,
      messages: session.messages,
    }
    return requestJson<ServerSessionPayload>(`/api/v1/sessions/${encodeURIComponent(session.id)}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },
  deleteSession: (sessionId: string) =>
    requestJson<{ deleted: boolean }>(`/api/v1/sessions/${encodeURIComponent(sessionId)}`, {
      method: 'DELETE',
    }),

  /** P9.3: Gửi phản hồi 👍/👎 kèm lý do về SQLite backend. */
  submitFeedback: (payload: {
    session_id?: string
    message_id: string
    query_text: string
    verdict?: string
    rating: 'up' | 'down'
    reason?: string
    note?: string
  }) =>
    requestJson<{ id: string }>('/api/v1/feedback', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
