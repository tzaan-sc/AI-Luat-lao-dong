import { describe, expect, it } from 'vitest'
import { parseSseFrames } from '../api'
import type { ChatMessage, ConsultationSession, QueryResponse } from '../types'
import {
  buildContextualFollowups,
  exportMessageMarkdown,
  formatDateVi,
  formatShortUnit,
  groupSessionsByDate,
} from '../utils'

describe('SSE stream frame parser (P9.2)', () => {
  it('parses complete multi-event SSE frames and preserves trailing partial chunk', () => {
    const raw =
      'event: stage\ndata: {"step":1,"code":"query_analysis","label":"Phân tích"}\n\n' +
      'event: token\ndata: {"chunk":"Không được ép làm thêm."}\n\n' +
      'event: done\ndata: {"predicted_verdict":"ILL'

    const { events, remainder } = parseSseFrames(raw)
    expect(events).toHaveLength(2)
    expect(events[0].event).toBe('stage')
    expect((events[0].data as { step: number }).step).toBe(1)
    expect(events[1].event).toBe('token')
    expect((events[1].data as { chunk: string }).chunk).toBe('Không được ép làm thêm.')
    expect(remainder).toContain('event: done')
  })

  it('handles Windows CRLF delimiters cleanly', () => {
    const raw = 'event: done\r\ndata: {"ok":true}\r\n\r\n'
    const { events, remainder } = parseSseFrames(raw)
    expect(events).toHaveLength(1)
    expect(events[0].event).toBe('done')
    expect(events[0].data).toEqual({ ok: true })
    expect(remainder).toBe('')
  })
})

describe('Vietnamese legal formatting & session utilities (P9.5)', () => {
  it('formats ISO dates and legal unit IDs accurately', () => {
    expect(formatDateVi('2026-05-10')).toBe('10/05/2026')
    expect(formatDateVi(null)).toBe('Hiện hành')
    expect(formatShortUnit('45-2019-QH14:v2021:Art107:Cl2:Pta')).toBe('Điều 107 K2 Đ.a (45-2019-QH14)')
  })

  it('groups pinned, today, and older sessions cleanly', () => {
    const now = new Date().toISOString()
    const old = new Date(Date.now() - 20 * 86400 * 1000).toISOString()
    const sessions: ConsultationSession[] = [
      { id: '1', title: 'Pinned', updatedAt: old, actorRole: 'auto', eventDate: '', pinned: true, messages: [] },
      { id: '2', title: 'Today', updatedAt: now, actorRole: 'auto', eventDate: '', pinned: false, messages: [] },
      { id: '3', title: 'Older', updatedAt: old, actorRole: 'auto', eventDate: '', pinned: false, messages: [] },
    ]
    const groups = groupSessionsByDate(sessions)
    expect(groups.map((g) => g.label)).toEqual(['ĐÃ GHIM', 'HÔM NAY', 'TRƯỚC ĐÓ'])
    expect(groups[0].items[0].id).toBe('1')
  })

  it('builds contextual followups and markdown export for ILLEGAL verdict', () => {
    const resp: QueryResponse = {
      query: 'Công ty sa thải trái luật',
      mode: 'live_llm',
      actor_role: 'employee',
      question_intent: 'COMPLIANCE_CHECK',
      legal_events: ['disciplinary_dismissal'],
      event_date: '2026-05-10',
      comparison_date: null,
      extracted_facts: [],
      predicted_verdict: 'ILLEGAL',
      verdict_label_vi: 'TRÁI PHÁP LUẬT',
      guard_reason: '',
      answer_text: 'Quyết định sa thải trái Điều 125 BLLĐ 2019.',
      conditions: [],
      exceptions: [],
      missing_info_questions: [],
      citations: [
        {
          unit_id: '45-2019-QH14:v2021:Art125',
          display_label: 'Điều 125 — Bộ luật Lao động 2019',
          doc_code: '45-2019-QH14',
          doc_title: 'Bộ luật Lao động 2019',
          version_tag: 'v2021',
          article_number: '125',
          effective_from: '2021-01-01',
          effective_to: null,
          status: 'active',
          context_header: '',
          excerpt: '',
          is_valid_at_event_date: true,
        },
      ],
      graph_trace: [],
      naive_comparison: null,
      latency_sec: 1.2,
      disclaimer: '',
    }

    const followups = buildContextualFollowups(resp)
    expect(followups.length).toBeGreaterThanOrEqual(2)
    expect(followups[0]).toContain('bồi thường')

    const msg: ChatMessage = {
      id: 'm1',
      role: 'assistant',
      content: resp.answer_text,
      timestamp: new Date().toISOString(),
      response: resp,
    }
    const md = exportMessageMarkdown(msg, resp.query)
    expect(md).toContain('TRÁI PHÁP LUẬT')
    expect(md).toContain('Điều 125 — Bộ luật Lao động 2019')
    expect(md).toContain('10/05/2026')
  })
})
