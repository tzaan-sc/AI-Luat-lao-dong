import type {
  ArticleDetailResponse,
  ArticleSearchResponse,
  BenchmarkResultsResponse,
  DocumentSummaryItem,
  HealthResponse,
  QueryResponse,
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
  query: (
    payload: {
      query: string
      actor_role: string
      event_date: string | null
      conversation_history: { role: 'user' | 'assistant'; content: string }[]
      compare_naive: boolean
      use_llm: boolean
      reasoning_mode?: 'fast' | 'deep'
    },
    signal?: AbortSignal,
  ) =>
    requestJson<QueryResponse>('/api/v1/query', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal,
    }),
}
