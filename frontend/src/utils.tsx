import type { ReactNode } from 'react'
import type { ChatMessage, ConsultationSession, QueryResponse } from './types'

export const STATUS_VI: Record<string, { label: string; tone: string }> = {
  SATISFIED: { label: 'Đáp ứng', tone: 'ok' },
  VIOLATED: { label: 'Vi phạm', tone: 'err' },
  MISSING_INFO: { label: 'Cần bổ sung', tone: 'warn' },
  NOT_APPLICABLE: { label: 'Không phát sinh', tone: 'muted' },
  TRIGGERED_VIOLATED: { label: 'Vi phạm ngoại lệ cấm', tone: 'err' },
  TRIGGERED_WAIVED: { label: 'Miễn báo trước', tone: 'teal' },
}

export const RELATION_VI: Record<string, string> = {
  EXCEPTION_OF: 'Ngoại lệ của',
  AMENDS: 'Sửa đổi',
  REPLACES: 'Thay thế',
  GUIDES: 'Hướng dẫn',
  REFERENCES: 'Dẫn chiếu',
}

export function formatDateVi(iso: string | null | undefined): string {
  if (!iso) return 'Hiện hành'
  const m = iso.match(/^(\d{4})-(\d{2})-(\d{2})$/)
  return m ? `${m[3]}/${m[2]}/${m[1]}` : iso
}

export function formatTimeVi(iso: string): string {
  try {
    const d = new Date(iso)
    return d.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

export function formatShortUnit(unitId: string): string {
  const parts = unitId.split(':')
  const doc = parts[0] || ''
  const rest = parts.slice(2).map((p) => {
    if (p.startsWith('Art')) return `Điều ${p.slice(3).replace(/^0+/, '') || '0'}`
    if (p.startsWith('Cl')) return `K${p.slice(2)}`
    if (p.startsWith('Pt')) return `Đ.${p.slice(2)}`
    return p
  })
  return `${rest.join(' ')} (${doc})`
}

export interface SessionGroup {
  label: string
  items: ConsultationSession[]
}

export function groupSessionsByDate(sessions: ConsultationSession[]): SessionGroup[] {
  const pinned: ConsultationSession[] = []
  const today: ConsultationSession[] = []
  const week: ConsultationSession[] = []
  const older: ConsultationSession[] = []

  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const sevenDaysAgo = startOfToday - 7 * 86400 * 1000

  for (const s of sessions) {
    if (s.pinned) {
      pinned.push(s)
      continue
    }
    const ts = new Date(s.updatedAt).getTime()
    if (ts >= startOfToday) today.push(s)
    else if (ts >= sevenDaysAgo) week.push(s)
    else older.push(s)
  }

  const groups: SessionGroup[] = []
  if (pinned.length > 0) groups.push({ label: 'ĐÃ GHIM', items: pinned })
  if (today.length > 0) groups.push({ label: 'HÔM NAY', items: today })
  if (week.length > 0) groups.push({ label: '7 NGÀY QUA', items: week })
  if (older.length > 0) groups.push({ label: 'TRƯỚC ĐÓ', items: older })
  return groups
}

/** Gợi ý câu hỏi tiếp theo thông minh dựa trên kết luận & sự kiện pháp lý hiện tại. */
export function buildContextualFollowups(resp: QueryResponse): string[] {
  const suggestions: string[] = []
  const events = new Set(resp.legal_events || [])

  if (resp.predicted_verdict === 'ILLEGAL') {
    suggestions.push('Hậu quả pháp lý và các khoản bồi thường khi chấm dứt hợp đồng trái pháp luật gồm những gì?')
    suggestions.push('Trình tự hòa giải và thời hiệu khởi kiện tranh chấp lao động được quy định ra sao?')
  } else if (resp.predicted_verdict === 'LEGAL') {
    suggestions.push('Người sử dụng lao động có nghĩa vụ thanh toán trợ cấp thôi việc và chốt sổ BHXH trong bao lâu?')
    suggestions.push('Thủ tục thông báo và bàn giao khi chấm dứt hợp đồng lao động cần lưu ý gì?')
  } else if (resp.predicted_verdict === 'CONDITIONAL_NEED_INFO') {
    suggestions.push('Nếu hợp đồng là không xác định thời hạn thì thời hạn báo trước là bao nhiêu ngày?')
    suggestions.push('Những trường hợp nào người sử dụng lao động bị cấm đơn phương chấm dứt hợp đồng?')
  } else {
    suggestions.push('Quy định này có thay đổi gì từ ngày 01/01/2026 hoặc 01/07/2026 không?')
    suggestions.push('Nghĩa vụ thanh toán quyền lợi khi chấm dứt hợp đồng theo quy định hiện hành là gì?')
  }

  if (events.has('unemployment_insurance') && suggestions.length < 3) {
    suggestions.push('Thời hạn nộp hồ sơ và mức hưởng trợ cấp thất nghiệp hằng tháng được tính thế nào?')
  }
  if (events.has('maternity_protection') && suggestions.length < 3) {
    suggestions.push('Người lao động đang nuôi con dưới 12 tháng tuổi còn được hưởng quyền lợi bảo vệ nào khác?')
  }

  return suggestions.slice(0, 3)
}

export function downloadTextFile(filename: string, content: string) {
  const blob = new Blob([content], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

export function exportMessageMarkdown(msg: ChatMessage, userQuery?: string): string {
  const lines: string[] = [
    `# Biên bản Thẩm định Pháp lý — LaoĐộngAI`,
    `- Thời gian xuất: ${new Date().toLocaleString('vi-VN')}`,
  ]
  if (msg.response) {
    lines.push(`- Kết luận: **${msg.response.verdict_label_vi}**`)
    lines.push(`- Mốc thời gian áp dụng: ${formatDateVi(msg.response.event_date)}`)
  }
  if (userQuery) {
    lines.push('', '## Tình huống / Câu hỏi', userQuery)
  }
  lines.push('', '## Nội dung phân tích', msg.content)
  if (msg.response && msg.response.citations.length > 0) {
    lines.push('', '## Căn cứ pháp lý đối chiếu')
    for (const c of msg.response.citations) {
      lines.push(
        `- **${c.display_label || formatShortUnit(c.unit_id)}** (Hiệu lực: ${formatDateVi(c.effective_from)} → ${formatDateVi(c.effective_to)})`,
      )
    }
  }
  lines.push(
    '',
    '---',
    '*Lưu ý: Thông tin mang tính tham khảo và hỗ trợ đối chiếu văn bản pháp luật, không thay thế tư vấn pháp lý chính thức của luật sư.*',
  )
  return lines.join('\n')
}

function escapeHtml(raw: string): string {
  return raw
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

/** P9.4: Mở cửa sổ in / xuất PDF chuẩn Biên bản Thẩm định Pháp lý. */
export function printConsultationMemo(msg: ChatMessage, userQuery?: string): boolean {
  const win = window.open('', '_blank', 'width=860,height=920')
  if (!win) {
    window.print()
    return false
  }
  const resp = msg.response
  const audit = msg.documentAudit
  const title = audit
    ? `Biên bản Rà soát Tài liệu — ${audit.filename}`
    : 'Biên bản Thẩm định Pháp lý — LaoĐộngAI'
  const verdict = audit
    ? `Mức độ rủi ro tổng thể: ${audit.overall_risk === 'HIGH' ? 'RỦI RO CAO' : audit.overall_risk === 'MEDIUM' ? 'RỦI RO TRUNG BÌNH' : 'RỦI RO THẤP'}`
    : resp?.verdict_label_vi || 'Tham khảo pháp luật lao động'
  const eventDate = audit?.event_date || resp?.event_date || ''
  const cits = audit?.citations || resp?.citations || []
  const calcs = resp?.calculations || []
  const bodyHtml = escapeHtml(msg.content)
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br/>')

  win.document.write(`<!doctype html>
<html lang="vi"><head><meta charset="utf-8"/>
<title>${escapeHtml(title)}</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; color: #111827; margin: 28px 36px; line-height: 1.55; font-size: 13.5px; }
  .memo-head { border-bottom: 2px solid #0f766e; padding-bottom: 12px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: flex-end; }
  .memo-brand { font-size: 18px; font-weight: 700; color: #0f766e; }
  .memo-meta { font-size: 12px; color: #4b5563; text-align: right; }
  .memo-verdict { background: #f0fdfa; border: 1px solid #99f6e4; padding: 10px 14px; border-radius: 8px; font-weight: 700; margin-bottom: 16px; color: #115e59; }
  h3 { font-size: 14px; margin: 16px 0 8px; color: #0f172a; border-left: 3px solid #0f766e; padding-left: 8px; }
  .memo-query { background: #f8fafc; border: 1px solid #e2e8f0; padding: 10px 12px; border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 12.5px; }
  th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }
  th { background: #f1f5f9; }
  .memo-footer { margin-top: 24px; padding-top: 10px; border-top: 1px dashed #cbd5e1; font-size: 11.5px; color: #64748b; }
  @media print { body { margin: 12mm; } }
</style></head><body>
  <div class="memo-head">
    <div><div class="memo-brand">LaoĐộngAI — Biên bản Thẩm định Pháp lý</div><div>CT-LegalRAG V2 • Pháp luật Lao động Việt Nam (2019–2026)</div></div>
    <div class="memo-meta">Ngày xuất: ${escapeHtml(new Date().toLocaleString('vi-VN'))}<br/>Mốc hiệu lực: ${escapeHtml(formatDateVi(eventDate))}</div>
  </div>
  <div class="memo-verdict">${escapeHtml(verdict)}</div>
  ${userQuery ? `<h3>1. Tình huống / Yêu cầu thẩm định</h3><div class="memo-query">${escapeHtml(userQuery)}</div>` : ''}
  <h3>2. Nội dung phân tích & lập luận</h3>
  <div>${bodyHtml}</div>
  ${
    calcs.length > 0
      ? `<h3>3. Kết quả tính toán pháp lý tất định</h3><ul>${calcs
          .map((c) => `<li><strong>${escapeHtml(c.title)}</strong> (${escapeHtml(c.legal_basis)}): ${escapeHtml(c.summary_vi)}</li>`)
          .join('')}</ul>`
      : ''
  }
  ${
    cits.length > 0
      ? `<h3>Căn cứ pháp lý đối chiếu</h3><table><thead><tr><th>Điều khoản</th><th>Hiệu lực</th><th>Trạng thái</th></tr></thead><tbody>${cits
          .map(
            (c) =>
              `<tr><td><strong>${escapeHtml(c.display_label || formatShortUnit(c.unit_id))}</strong></td><td>${escapeHtml(formatDateVi(c.effective_from))} → ${escapeHtml(formatDateVi(c.effective_to))}</td><td>${c.is_valid_at_event_date ? 'Còn hiệu lực' : 'Tham khảo'}</td></tr>`,
          )
          .join('')}</tbody></table>`
      : ''
  }
  <div class="memo-footer">Lưu ý miễn trừ trách nhiệm: Biên bản do hệ thống AI nghiên cứu CT-LegalRAG tổng hợp từ văn bản pháp luật chính thức, chỉ mang tính tham khảo học thuật và hỗ trợ rà soát, không thay thế ý kiến tư vấn pháp lý chính thức của luật sư.</div>
  <script>window.onload = function(){ window.focus(); window.print(); };</script>
</body></html>`)
  win.document.close()
  return true
}

export function exportSessionMarkdown(session: ConsultationSession): string {
  const lines: string[] = [
    `# Phiên tư vấn: ${session.title}`,
    `- Mốc thời gian mặc định: ${formatDateVi(session.eventDate)}`,
    `- Xuất lúc: ${new Date().toLocaleString('vi-VN')}`,
    '',
  ]
  for (const m of session.messages) {
    const who = m.role === 'user' ? 'Người dùng' : 'LaoĐộngAI'
    lines.push(`### ${who} (${formatTimeVi(m.timestamp)})`)
    if (m.response) {
      lines.push(`> **${m.response.verdict_label_vi}** • Mốc ${formatDateVi(m.response.event_date)}`)
      lines.push('')
    }
    lines.push(m.content)
    if (m.response && m.response.citations.length > 0) {
      lines.push('', '**Căn cứ pháp lý:**')
      for (const c of m.response.citations) {
        lines.push(`- ${c.display_label || formatShortUnit(c.unit_id)}`)
      }
    }
    lines.push('')
  }
  return lines.join('\n')
}

/** Render nhẹ nhàng định dạng tiêu đề, **đậm**, *nghiêng*, danh sách gạch đầu dòng & đánh số. */
export function renderRichLegalText(text: string): ReactNode {
  const lines = text.split('\n')
  return lines.map((line, idx) => {
    const trimmed = line.trim()
    if (!trimmed) return <div key={idx} className="prose-gap" />
    if (trimmed.startsWith('### ')) {
      return (
        <h4 key={idx} className="prose-h4">
          {parseInlineEmphasis(trimmed.slice(4))}
        </h4>
      )
    }
    if (trimmed.startsWith('## ')) {
      return (
        <h3 key={idx} className="prose-h3">
          {parseInlineEmphasis(trimmed.slice(3))}
        </h3>
      )
    }
    const numMatch = trimmed.match(/^(\d+\.)\s+(.*)$/)
    if (numMatch) {
      return (
        <div key={idx} className="prose-numbered">
          <span className="prose-num">{numMatch[1]}</span>
          <span>{parseInlineEmphasis(numMatch[2])}</span>
        </div>
      )
    }
    const isBullet = trimmed.startsWith('- ') || trimmed.startsWith('• ') || trimmed.startsWith('* ')
    const content = isBullet ? trimmed.slice(2) : trimmed
    const nodes = parseInlineEmphasis(content)
    if (isBullet) {
      return (
        <div key={idx} className="prose-bullet">
          <span className="bullet-dot" />
          <span>{nodes}</span>
        </div>
      )
    }
    return (
      <p key={idx} className="prose-p">
        {nodes}
      </p>
    )
  })
}

function parseInlineEmphasis(text: string): ReactNode[] {
  const out: ReactNode[] = []
  const regex = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g
  let last = 0
  let match: RegExpExecArray | null
  let key = 0
  while ((match = regex.exec(text)) !== null) {
    if (match.index > last) {
      out.push(text.slice(last, match.index))
    }
    const token = match[0]
    if (token.startsWith('**')) {
      out.push(<strong key={key++}>{token.slice(2, -2)}</strong>)
    } else if (token.startsWith('`')) {
      out.push(
        <code key={key++} className="prose-code">
          {token.slice(1, -1)}
        </code>,
      )
    } else {
      out.push(<em key={key++}>{token.slice(1, -1)}</em>)
    }
    last = match.index + token.length
  }
  if (last < text.length) out.push(text.slice(last))
  return out
}
