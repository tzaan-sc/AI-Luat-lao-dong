import type {
  ArticleDetailResponse,
  BenchmarkResultsResponse,
  DemoScenarioItem,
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
  demoScenarios: () => requestJson<DemoScenarioItem[]>('/api/v1/demo-scenarios'),
  benchmarkResults: () => requestJson<BenchmarkResultsResponse>('/api/v1/benchmark-results'),
  article: (unitId: string) =>
    requestJson<ArticleDetailResponse>(`/api/v1/articles/${encodeURIComponent(unitId)}`),
  query: (payload: {
    query: string
    actor_role: string
    event_date: string | null
    compare_naive: boolean
    use_llm: boolean
  }) =>
    requestJson<QueryResponse>('/api/v1/query', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
