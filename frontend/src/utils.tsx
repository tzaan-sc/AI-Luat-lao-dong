import type { ReactNode } from 'react'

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

/** Render nhẹ nhàng định dạng **đậm** / *nghiêng* và danh sách gạch đầu dòng thành JSX gọn sạch. */
export function renderRichLegalText(text: string): ReactNode {
  const lines = text.split('\n')
  return lines.map((line, idx) => {
    const trimmed = line.trim()
    if (!trimmed) return <div key={idx} className="prose-gap" />
    const isBullet = trimmed.startsWith('- ') || trimmed.startsWith('• ')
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
  const regex = /(\*\*[^*]+\*\*|\*[^*]+\*)/g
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
    } else {
      out.push(<em key={key++}>{token.slice(1, -1)}</em>)
    }
    last = match.index + token.length
  }
  if (last < text.length) out.push(text.slice(last))
  return out
}
