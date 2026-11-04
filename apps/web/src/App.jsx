import { useEffect, useMemo, useState } from 'react'
import {
  AI_STATE, EVENT_LABELS, STATUS_TONE, TENANTS, factLabel, flagInfo, humanize, money, when,
} from './format.js'

const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080'
const q = tenant => `tenantId=${encodeURIComponent(tenant)}`

async function getJson(url, options) {
  const response = await fetch(url, options)
  if (!response.ok) {
    const error = new Error(`HTTP ${response.status}`)
    error.status = response.status
    throw error
  }
  return response.json()
}

export default function App() {
  const [tenant, setTenant] = useState(TENANTS[0].id)
  const [cases, setCases] = useState([])
  const [details, setDetails] = useState({})
  const [selected, setSelected] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showHow, setShowHow] = useState(false)

  // Load the queue, then every case's detail so the queue can show its issues up front.
  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    setCases([]); setDetails({}); setSelected(''); setError(''); setLoading(true)
    getJson(`${API}/api/cases?${q(tenant)}`, { signal })
      .then(rows => {
        setCases(rows)
        setSelected(rows.find(r => r.caseId === 'CASE-003')?.caseId ?? rows[0]?.caseId ?? '')
        return Promise.all(rows.map(r =>
          getJson(`${API}/api/cases/${encodeURIComponent(r.caseId)}?${q(tenant)}`, { signal })
            .then(d => setDetails(prev => ({ ...prev, [r.caseId]: d })))))
      })
      .catch(e => { if (!signal.aborted) setError(e.message) })
      .finally(() => { if (!signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [tenant])

  const detail = details[selected]
  const flaggedCount = cases.filter(c => details[c.caseId]?.flags.length).length

  return <div className="app">
    <header className="topbar">
      <div className="brand">
        <span className="logo" aria-hidden="true">◆</span>
        <div>
          <strong>PaymentOps Workbench</strong>
          <small>Investigate payment problems: facts first, AI second, a human decides.</small>
        </div>
      </div>
      <div className="topbar-actions">
        <label className="tenant">
          <span>Workspace</span>
          <select value={tenant} onChange={e => setTenant(e.target.value)}>
            {TENANTS.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
          </select>
        </label>
        <button className="ghost" onClick={() => setShowHow(s => !s)} aria-expanded={showHow}>
          {showHow ? 'Hide' : 'How it works'}
        </button>
      </div>
    </header>

    {showHow && <HowItWorks />}

    {error && <div className="banner danger" role="alert">
      Could not reach the API ({error}). Start it with <code>make db-up</code> and <code>make dev-api</code>.
    </div>}

    <div className="layout">
      <aside className="queue" aria-label="Case queue">
        <div className="queue-head">
          <h2>Case queue</h2>
          {!loading && <span className="muted">{flaggedCount} of {cases.length} need attention</span>}
        </div>
        {loading && cases.length === 0 && <p className="muted pad">Loading cases…</p>}
        {!loading && !error && cases.length === 0 && <p className="muted pad">No cases in this workspace.</p>}
        <ul>
          {cases.map(c => {
            const flags = details[c.caseId]?.flags ?? []
            return <li key={c.caseId}>
              <button className="queue-item" aria-pressed={c.caseId === selected} onClick={() => setSelected(c.caseId)}>
                <span className="row">
                  <span className="case-title">{c.title}</span>
                  <span className="amount">{money(c.amountMinor, c.currency)}</span>
                </span>
                <span className="row">
                  <span className="muted mono">{c.caseId}</span>
                  <StatusPill status={c.paymentStatus} small />
                </span>
                {flags.length > 0 && <span className="chips">
                  {flags.map(f => <span key={f.code} className={`chip ${flagInfo(f.code).tone}`}>{flagInfo(f.code).short}</span>)}
                </span>}
              </button>
            </li>
          })}
        </ul>
      </aside>

      <main className="workspace">
        {selected && !detail && !error && <p className="muted pad">Loading case…</p>}
        {detail && <CaseView key={`${tenant}/${selected}`} tenant={tenant} detail={detail} />}
      </main>
    </div>

    <footer className="footer">
      Demo with synthetic data only. It never touches real payments or moves money. Switching workspace is a demo filter, not a login.
    </footer>
  </div>
}

function HowItWorks() {
  const steps = [
    { n: 1, title: 'Gather the facts', body: 'The Java API reads the payment events in order and runs fixed rules (duplicate, late, missing step). No AI is involved, so the same input always gives the same flags.' },
    { n: 2, title: 'AI summarizes, with citations', body: 'Only server-chosen facts go to the AI service. Every statement it returns must cite an event or policy ID. Anything uncited, malformed or too slow is rejected.' },
    { n: 3, title: 'A person decides', body: 'The investigator writes a note and approves it. Approval is versioned, so a stale or double click can’t approve twice, and each approval leaves one audit record.' },
  ]
  return <section className="how" aria-label="How it works">
    {steps.map(s => <div key={s.n} className="how-step">
      <span className="step-num">{s.n}</span>
      <div><strong>{s.title}</strong><p>{s.body}</p></div>
    </div>)}
    <p className="how-stack muted">React UI → Spring Boot API → PostgreSQL + pgvector · FastAPI AI boundary (deterministic mock by default)</p>
  </section>
}

function StatusPill({ status, small }) {
  return <span className={`pill ${STATUS_TONE[status] ?? 'muted'} ${small ? 'small' : ''}`}>{humanize(status)}</span>
}

function CaseView({ tenant, detail }) {
  const { paymentCase: pc, events, flags, policies } = detail
  const flaggedEvents = useMemo(() => new Set(flags.flatMap(f => f.eventIds)), [flags])
  const eventById = useMemo(() => Object.fromEntries(events.map(e => [e.eventId, e])), [events])
  const [aiDone, setAiDone] = useState(false)
  const [decision, setDecision] = useState(null)

  const sourceLabel = id => {
    const base = id.split('#')[0]
    if (eventById[base]) return EVENT_LABELS[eventById[base].eventType] ?? humanize(eventById[base].eventType)
    if (base.startsWith('POL-')) {
      const [name, version] = base.split('@')
      return `Policy ${humanize(name.replace('POL-', ''))}${version ? ` v${version}` : ''}`
    }
    return base
  }

  return <article className="case">
    <header className="case-head">
      <div>
        <p className="muted mono">{pc.caseId} · observed {when(pc.observedAt)}</p>
        <h1>{pc.title}</h1>
      </div>
      <div className="case-amount">
        <span className="big">{money(pc.amountMinor, pc.currency)}</span>
        <StatusPill status={pc.paymentStatus} />
      </div>
    </header>

    <Verdict flags={flags} />

    <ol className="stepper" aria-label="Investigation steps">
      <li className="done"><span>1</span>Review evidence</li>
      <li className={aiDone ? 'done' : 'current'}><span>2</span>AI summary</li>
      <li className={decision === 'APPROVED' ? 'done' : aiDone ? 'current' : ''}><span>3</span>Decision</li>
    </ol>

    <Step n={1} title="Evidence" subtitle="What actually happened, in order. Computed by rules, with no AI involved.">
      {flags.length > 0 && <div className="issues">
        {flags.map(f => <div key={f.code} className={`issue ${flagInfo(f.code).tone}`}>
          <strong>{flagInfo(f.code).label}</strong>
          <p>{f.explanation}</p>
          <div className="chips">
            <span className="chip source" title={f.policySourceId}>{sourceLabel(f.policySourceId)}</span>
            {f.eventIds.map(id => <span key={id} className="chip source" title={id}>{sourceLabel(id)}</span>)}
          </div>
        </div>)}
      </div>}

      <h3 className="sub">Payment timeline</h3>
      {events.length === 0
        ? <p className="empty">No payment events were recorded for this case.</p>
        : <ol className="timeline">
          {events.map(e => {
            const flagged = flaggedEvents.has(e.eventId)
            const late = e.receivedAt !== e.occurredAt
            return <li key={e.eventId} className={flagged ? 'flagged' : ''}>
              <span className="dot" aria-hidden="true" />
              <div className="tl-body">
                <div className="row">
                  <strong>{EVENT_LABELS[e.eventType] ?? humanize(e.eventType)}</strong>
                  {flagged && <span className="chip warn">Flagged</span>}
                </div>
                <span className="muted">{when(e.occurredAt)}</span>
                {late && <span className="muted small"> · reported {when(e.receivedAt)}</span>}
                <div className="mono tiny muted">{e.eventId} · provider ref {e.providerEventId}</div>
              </div>
            </li>
          })}
        </ol>}

      <details className="policies">
        <summary>Policies applied ({policies.length})</summary>
        {policies.map(p => <div key={`${p.policyId}@${p.version}`} className="policy">
          <strong>{p.title}</strong> <span className="muted small">v{p.version} · effective {p.effectiveDate}</span>
          <p>{p.body}</p>
        </div>)}
      </details>
    </Step>

    <Step n={2} title="AI summary" subtitle="The AI only sees facts the server picked. Every line must cite a source, or it is rejected.">
      <AiReview tenant={tenant} caseId={pc.caseId} sourceLabel={sourceLabel} onDone={() => setAiDone(true)} />
    </Step>

    <Step n={3} title="Investigator decision" subtitle="A person writes the conclusion and approves it. Each approval is recorded once.">
      <Decision tenant={tenant} caseId={pc.caseId} onStatus={setDecision} />
    </Step>

    <UnderTheHood tenant={tenant} pc={pc} />
  </article>
}

function Verdict({ flags }) {
  if (flags.length === 0) {
    return <div className="banner ok">
      <strong>No issues found by the rules.</strong> This isn't proof the payment is correct. It means no configured check fired.
    </div>
  }
  return <div className="banner warn">
    <strong>{flags.length === 1 ? '1 issue needs' : `${flags.length} issues need`} human review:</strong>{' '}
    {flags.map(f => flagInfo(f.code).label).join(' · ')}
  </div>
}

function Step({ n, title, subtitle, children }) {
  return <section className="step">
    <header>
      <span className="step-num">{n}</span>
      <div><h2>{title}</h2><p className="muted">{subtitle}</p></div>
    </header>
    <div className="step-body">{children}</div>
  </section>
}

function AiReview({ tenant, caseId, sourceLabel, onDone }) {
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)

  async function run() {
    setBusy(true); setResult(null)
    try {
      setResult(await getJson(`${API}/api/cases/${encodeURIComponent(caseId)}/analysis?${q(tenant)}`, { method: 'POST' }))
    } catch (e) {
      setResult({ state: 'provider_error', error: { message: `Request failed (${e.message})` }, facts: [], missing_info: [], next_step: 'Keep the case in human review.' })
    } finally {
      setBusy(false); onDone()
    }
  }

  const state = result && (AI_STATE[result.state] ?? { label: humanize(result.state), tone: 'muted' })
  return <div>
    <button onClick={run} disabled={busy}>{busy ? 'Summarizing…' : result ? 'Run again' : 'Generate AI summary'}</button>
    {result && <div className={`ai-result ${state.tone}`}>
      <div className="row">
        <span className={`pill ${state.tone}`}>{state.label}</span>
        {result.source && <span className="muted small">engine: {result.source}</span>}
      </div>
      {result.facts?.length > 0 && <ul className="facts">
        {result.facts.map(f => <li key={f.fact_id}>
          <span><strong>{factLabel(f.fact_id)}:</strong> {f.value}</span>
          <span className="chips">{f.source_ids.map(id => <span key={id} className="chip source" title={id}>{sourceLabel(id)}</span>)}</span>
        </li>)}
      </ul>}
      {result.missing_info?.length > 0 && <p><strong>Missing:</strong> {result.missing_info.map(humanize).join(', ')}</p>}
      {result.error?.message && <p className="err">{result.error.message}</p>}
      <p className="next"><strong>Suggested next step:</strong> {result.next_step}</p>
    </div>}
  </div>
}

function Decision({ tenant, caseId, onStatus }) {
  const [note, setNote] = useState('')
  const [draft, setDraft] = useState(null)
  const [message, setMessage] = useState('')

  // Show a note saved in an earlier session instead of letting the user hit a version conflict.
  useEffect(() => {
    const controller = new AbortController()
    getJson(`${API}/api/cases/${encodeURIComponent(caseId)}/draft?${q(tenant)}`, { signal: controller.signal })
      .then(saved => { setDraft(saved); setNote(saved.note); onStatus(saved.reviewStatus) })
      .catch(() => {})
    return () => controller.abort()
  }, [tenant, caseId])

  async function post(path, body) {
    setMessage('')
    try {
      const saved = await getJson(`${API}/api/cases/${encodeURIComponent(caseId)}/draft${path}?${q(tenant)}`,
        { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      setDraft(saved); onStatus(saved.reviewStatus)
    } catch (e) {
      setMessage(e.status === 409
        ? 'Someone changed this note since you opened it, so your save was rejected to protect the audit trail. Reload the case to see the latest version.'
        : `Could not save (${e.message}).`)
    }
  }

  const approved = draft?.reviewStatus === 'APPROVED'
  return <div className="decision">
    <textarea value={note} maxLength="2000" disabled={approved} onChange={e => setNote(e.target.value)}
      placeholder="e.g. Second capture notice is a provider resend of the same event. Customer was charged once. No refund needed." />
    <div className="row left">
      <button className="secondary" disabled={approved || !note.trim()} onClick={() => post('', { note, expectedVersion: draft?.version ?? 0 })}>
        {draft ? 'Update draft' : 'Save draft'}
      </button>
      <button disabled={!draft || approved} onClick={() => post('/approve', { expectedVersion: draft.version })}>Approve</button>
      {draft && <span className={`pill ${approved ? 'ok' : 'info'}`}>{approved ? 'Approved' : 'Draft'} · v{draft.version}</span>}
    </div>
    {approved && <p className="muted small">Approved by {draft.reviewerId}. One audit event was written. Approving is a record, not a money movement.</p>}
    {message && <p className="err">{message}</p>}
  </div>
}

function UnderTheHood({ tenant, pc }) {
  const [query, setQuery] = useState('duplicate capture notification')
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)

  async function search(strategy) {
    if (!query.trim()) return
    setBusy(true)
    try {
      const params = new URLSearchParams({ tenantId: tenant, asOf: pc.observedAt.slice(0, 10), query, strategy, limit: '3' })
      setResult(await getJson(`${API}/api/policies/search?${params}`))
    } catch (e) {
      setResult({ error: e.message, results: [] })
    } finally { setBusy(false) }
  }

  return <details className="hood">
    <summary>Under the hood: policy search</summary>
    <p className="muted">
      Searches the policy library as of this case's date ({pc.observedAt.slice(0, 10)}), limited to this workspace.
      Old versions and other workspaces' policies are filtered out <em>before</em> ranking. “Vector” uses offline test vectors, not a live embedding model.
    </p>
    <div className="row left">
      <input value={query} maxLength="200" onChange={e => setQuery(e.target.value)} aria-label="Policy search query" />
      <button className="secondary" onClick={() => search('keyword')} disabled={busy}>Keyword</button>
      <button className="secondary" onClick={() => search('vector')} disabled={busy}>Vector (offline)</button>
    </div>
    {result?.error && <p className="err">{result.error}</p>}
    {result && !result.error && <div className="search-results">
      <p className="muted small">{result.strategy} · {result.embeddingModel} ({result.embeddingDimensions}d){result.offlineOnly ? ' · offline-only' : ''}</p>
      {result.results.length === 0 && <p className="empty">No matching policy for this workspace and date.</p>}
      {result.results.map(r => <div key={r.sourceId} className="policy">
        <strong className="mono">{r.sourceId}</strong> <span className="muted small">score {r.score.toFixed(3)} · {r.tenantScope} · effective {r.effectiveDate}</span>
        <p>{r.text}</p>
      </div>)}
    </div>}
  </details>
}
