export interface CitationDetail {
  unit_id: string
  display_label: string
  doc_code: string
  doc_title: string
  version_tag: string
  article_number: string
  effective_from: string
  effective_to: string | null
  status: string
  context_header: string
  excerpt: string
  is_valid_at_event_date: boolean
}

export interface ConditionCheckItem {
  condition_id: string
  description: string
  status: string
  citation: string | null
  rationale: string
}

export interface ExceptionCheckItem {
  exception_id: string
  description: string
  effect: string
  status: string
  citation: string | null
  rationale: string
}

export interface GraphTraceEdge {
  source_id: string
  relation: string
  target_id: string
  effective_date: string | null
}

export interface NaiveComparisonPayload {
  system_name: string
  predicted_verdict: string
  answer_text: string
  citations: CitationDetail[]
  temporal_warnings: string[]
}

export interface CalculationItem {
  tool_name: string
  title: string
  summary_vi: string
  legal_basis: string
}

export interface QueryResponse {
  query: string
  rewritten_query?: string | null
  mode: 'live_llm' | 'offline_verified_demo'
  model_used?: string | null
  semantic_search_used?: boolean
  pii_masked_count?: number
  actor_role: string
  question_intent: string
  legal_events: string[]
  event_date: string
  comparison_date: string | null
  extracted_facts: string[]
  predicted_verdict: string
  verdict_label_vi: string
  guard_reason: string
  answer_text: string
  calculations?: CalculationItem[]
  conditions: ConditionCheckItem[]
  exceptions: ExceptionCheckItem[]
  missing_info_questions: string[]
  citations: CitationDetail[]
  graph_trace: GraphTraceEdge[]
  naive_comparison: NaiveComparisonPayload | null
  latency_sec: number
  disclaimer: string
}

export interface ArticleVersionSummary {
  unit_id: string
  version_tag: string
  effective_from: string
  effective_to: string | null
  status: string
  amending_doc_code: string | null
}

export interface ArticleDetailResponse {
  unit_id: string
  doc_code: string
  doc_title: string
  version_tag: string
  hierarchy_level: string
  article_number: string
  effective_from: string
  effective_to: string | null
  status: string
  context_header: string
  text: string
  version_history: ArticleVersionSummary[]
  related_edges: GraphTraceEdge[]
}

export interface DocumentSummaryItem {
  doc_code: string
  title: string
  doc_type: string
  effective_from: string
  effective_to: string | null
  status: string
  article_count: number
  unit_count: number
}

export interface ArticleSearchHit {
  unit_id: string
  display_label: string
  doc_code: string
  doc_title: string
  version_tag: string
  hierarchy_level: string
  article_number: string
  effective_from: string
  effective_to: string | null
  status: string
  context_header: string
  excerpt: string
}

export interface ArticleSearchResponse {
  total: number
  items: ArticleSearchHit[]
}

export interface HealthResponse {
  status: string
  corpus_units: number
  ontology_events: number
  services: Record<string, { status: string; detail: string }>
}

export interface BenchmarkResultsResponse {
  main_table: Record<string, string>[]
  ablation_table: Record<string, string>[]
  chunking_table: Record<string, string>[]
}

export interface DocumentRiskItem {
  finding_id: string
  severity: 'HIGH' | 'MEDIUM' | 'LOW'
  title: string
  excerpt: string
  explanation: string
  legal_basis: string
  citation_unit_id: string
  recommendation: string
}

export interface DocumentAnalyzeResponse {
  filename: string
  file_type: string
  char_count: number
  sections: number
  doc_kind: string
  event_date: string
  mode: 'live_llm' | 'offline_verified_demo'
  model_used?: string | null
  pii_masked_count: number
  overall_risk: 'HIGH' | 'MEDIUM' | 'LOW'
  extracted_fields: Record<string, string>
  findings: DocumentRiskItem[]
  citations: CitationDetail[]
  summary_vi: string
  detailed_review: string
  latency_sec: number
}

export interface StreamStageEvent {
  step: number
  code: string
  label: string
  event_date?: string
  passages_count?: number
  pii_masked_count?: number
  calc_count?: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  response?: QueryResponse
  documentAudit?: DocumentAnalyzeResponse
  feedback?: 'up' | 'down'
  feedbackReason?: string
  editedAt?: string
}

export interface ConsultationSession {
  id: string
  title: string
  updatedAt: string
  actorRole: 'auto' | 'employee' | 'employer' | 'both'
  eventDate: string
  pinned?: boolean
  messages: ChatMessage[]
}
