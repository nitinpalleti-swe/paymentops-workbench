import { useEffect, useState } from 'react'
import MockAnalysis from './MockAnalysis.jsx'

const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080'

export default function App() {
  const [tenant, setTenant] = useState('TENANT-ALPHA')
  const [cases, setCases] = useState([])
  const [selected, setSelected] = useState('')
  const [detail, setDetail] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    setCases([])
    setSelected('')
    setDetail(null)
    setError('')
    setLoading(true)
    fetch(`${API}/api/cases?tenantId=${encodeURIComponent(tenant)}`, { signal: controller.signal })
      .then(r => { if (!r.ok) throw new Error(`Case list returned HTTP ${r.status}`); return r.json() })
      .then(rows => { setCases(rows); setSelected(rows[0]?.caseId ?? '') })
      .catch(e => { if (!controller.signal.aborted) setError(e.message) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [tenant])

  useEffect(() => {
    if (!selected) return
    const controller = new AbortController()
    setDetail(null)
    setError('')
    fetch(`${API}/api/cases/${encodeURIComponent(selected)}?tenantId=${encodeURIComponent(tenant)}`,
      { signal: controller.signal })
      .then(r => { if (!r.ok) throw new Error(`Case detail returned HTTP ${r.status}`); return r.json() })
      .then(setDetail)
      .catch(e => { if (!controller.signal.aborted) setError(e.message) })
    return () => controller.abort()
  }, [tenant, selected])

  function changeTenant(value) {
    setSelected('')
    setDetail(null)
    setCases([])
    setTenant(value)
  }

  return <main>
    <p className="eyebrow">Synthetic development examples</p>
    <h1>Payment Investigation Workbench</h1>
    <p className="intro">Explore recorded payment facts and rule-based evidence gaps. Flags require human review and cannot move money.</p>
    <label htmlFor="tenant">Demo tenant (not authentication)</label>{' '}
    <select id="tenant" value={tenant} onChange={e => changeTenant(e.target.value)}>
      <option value="TENANT-ALPHA">Synthetic Alpha</option>
      <option value="TENANT-BETA">Synthetic Beta</option>
    </select>
    {loading && <p role="status">Loading cases…</p>}
    {error && <p role="alert" className="error">{error}. Check that PostgreSQL is seeded and Spring is running.</p>}
    {!loading && !error && cases.length === 0 && <p>No cases for this tenant.</p>}
    <nav aria-label="Payment cases" className="case-list">
      {cases.map(c => <button key={c.caseId} aria-pressed={c.caseId === selected} onClick={() => setSelected(c.caseId)}>
        <strong>{c.caseId}</strong><span>{c.title}</span><small>{c.paymentStatus}</small>
      </button>)}
    </nav>
    {selected && !detail && !error && <p role="status">Loading timeline…</p>}
    {detail && <section aria-live="polite" aria-labelledby="detail-title">
      <h2 id="detail-title">{detail.paymentCase.caseId}: {detail.paymentCase.title}</h2>
      <dl>
        <div><dt>Recorded status</dt><dd>{detail.paymentCase.paymentStatus}</dd></div>
        <div><dt>Amount (minor units)</dt><dd>{detail.paymentCase.amountMinor} {detail.paymentCase.currency}</dd></div>
        <div><dt>Observation time</dt><dd>{detail.paymentCase.observedAt}</dd></div>
        <div><dt>Fixture version</dt><dd>{detail.paymentCase.fixtureVersion}</dd></div>
      </dl>
      <h3>Rule-based flags</h3>
      {detail.flags.length === 0 && <p>No configured rule triggered. This does not certify the payment as correct.</p>}
      {detail.flags.map(f => <div className="flag" key={f.code}>
        <strong>{f.code}</strong><p>{f.explanation}</p>
        <small>Policy: {f.policySourceId} · Evidence: {f.eventIds.join(', ') || 'empty timeline'}</small>
      </div>)}
      <h3>Event timeline</h3>
      <p>Ordered by occurrence time, then receipt time, then event ID. Times are UTC.</p>
      {detail.events.length === 0 && <p>No recorded events.</p>}
      <ol className="timeline">{detail.events.map(e => <li key={e.eventId}>
        <strong>{e.eventType}</strong> · <time>{e.occurredAt}</time>
        <div>Received: {e.receivedAt}</div>
        <small>{e.eventId} · {e.providerEventId}</small>
      </li>)}</ol>
      <h3>Relevant synthetic policies</h3>
      {detail.policies.map(p => <details key={`${p.policyId}@${p.version}`}>
        <summary>{p.policyId}@{p.version}: {p.title} — effective {p.effectiveDate}</summary>
        <p>{p.body}</p>
      </details>)}
    </section>}
    <details className="legacy"><summary>Earlier deterministic Python demo (requires FastAPI)</summary><MockAnalysis /></details>
  </main>
}
