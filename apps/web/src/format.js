// Plain-English labels and formatting so the UI reads like a product, not a test log.

export const FLAG_INFO = {
  DUPLICATE_EVENT: { label: 'Duplicate notification', tone: 'warn', short: 'Duplicate' },
  DELAYED_SETTLEMENT: { label: 'Settlement is late', tone: 'warn', short: 'Delayed' },
  MISSING_AUTHORIZATION: { label: 'No authorization on record', tone: 'danger', short: 'No auth' },
  MISSING_CAPTURE: { label: 'No capture on record', tone: 'danger', short: 'No capture' },
  NO_EVENTS: { label: 'No payment events recorded', tone: 'danger', short: 'No events' },
  REVERSAL_RECORDED: { label: 'Payment was reversed', tone: 'info', short: 'Reversed' },
}

export function flagInfo(code) {
  return FLAG_INFO[code] ?? { label: humanize(code), tone: 'warn', short: humanize(code) }
}

export const EVENT_LABELS = {
  AUTHORIZED: 'Payment authorized',
  CAPTURED: 'Funds captured',
  SETTLED: 'Funds settled',
  REVERSED: 'Payment reversed',
}

export const STATUS_TONE = {
  SETTLED: 'ok',
  CAPTURED: 'info',
  AUTHORIZED: 'info',
  REVERSED: 'warn',
  UNKNOWN: 'muted',
}

export const TENANTS = [
  { id: 'TENANT-ALPHA', name: 'Alpha Merchants' },
  { id: 'TENANT-BETA', name: 'Beta Marketplace' },
]

export function humanize(code = '') {
  const text = String(code).replace(/_/g, ' ').toLowerCase()
  return text.charAt(0).toUpperCase() + text.slice(1)
}

export function money(amountMinor, currency) {
  try {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency }).format(amountMinor / 100)
  } catch {
    return `${(amountMinor / 100).toFixed(2)} ${currency}`
  }
}

export function when(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  return d.toLocaleString('en-US', {
    month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: 'UTC',
  }) + ' UTC'
}

export function factLabel(factId = '') {
  if (factId.startsWith('rule_flag_')) return `Issue: ${flagInfo(factId.slice('rule_flag_'.length)).label}`
  if (factId.startsWith('policy_')) return 'Policy excerpt'
  return humanize(factId)
}

export const AI_STATE = {
  success: { label: 'Summary ready', tone: 'ok' },
  insufficient_evidence: { label: 'Not enough evidence', tone: 'warn' },
  provider_error: { label: 'AI unavailable — kept for human review', tone: 'danger' },
}
