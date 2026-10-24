import { useEffect, useState } from 'react'

const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080'

export default function App() {
  const [tenant, setTenant] = useState('TENANT-ALPHA')
  const [cases, setCases] = useState([])
  const [selected, setSelected] = useState('')
  const [detail, setDetail] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [analysis, setAnalysis] = useState(null)
  const [analysisLoading, setAnalysisLoading] = useState(false)
  const [policyQuery, setPolicyQuery] = useState('arrival payment order')
  const [retrieval, setRetrieval] = useState(null)
  const [retrievalLoading, setRetrievalLoading] = useState(false)
  const [draftNote, setDraftNote] = useState('')
  const [draft, setDraft] = useState(null)
  const [draftError, setDraftError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    setCases([])
    setSelected('')
    setDetail(null)
    setAnalysis(null)
    setRetrieval(null)
    setDraft(null)
    setDraftNote('')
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
    setAnalysis(null)
    setRetrieval(null)
    setDraft(null)
    setDraftNote('')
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

  async function saveDraft() {
    setDraftError('')
    const response = await fetch(`${API}/api/cases/${encodeURIComponent(selected)}/draft?tenantId=${encodeURIComponent(tenant)}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ note: draftNote, expectedVersion: draft?.version ?? 0 }) })
    if (!response.ok) return setDraftError(`Draft returned HTTP ${response.status}`)
    setDraft(await response.json())
  }
  async function approveDraft() {
    setDraftError('')
    const response = await fetch(`${API}/api/cases/${encodeURIComponent(selected)}/draft/approve?tenantId=${encodeURIComponent(tenant)}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ expectedVersion: draft?.version }) })
    if (!response.ok) return setDraftError(`Approval returned HTTP ${response.status}`)
    setDraft(await response.json())
  }

  async function requestAnalysis() {
    setAnalysisLoading(true)
    setAnalysis(null)
    try {
      const response = await fetch(`${API}/api/cases/${encodeURIComponent(selected)}/analysis?tenantId=${encodeURIComponent(tenant)}`, { method: 'POST' })
      if (!response.ok) throw new Error(`Analysis returned HTTP ${response.status}`)
      setAnalysis(await response.json())
    } catch (requestError) {
      setAnalysis({ state: 'provider_error', error: { code: 'browser_request_failed', message: requestError.message, retryable: true }, missing_info: [], facts: [], next_step: 'Keep the case in human review.', review_status: 'required', source: 'browser-boundary' })
    } finally {
      setAnalysisLoading(false)
    }
  }

  async function searchPolicies(strategy) {
    if (!detail || !policyQuery.trim()) return
    setRetrievalLoading(true)
    try {
      const params = new URLSearchParams({ tenantId: tenant, asOf: detail.paymentCase.observedAt.slice(0, 10), query: policyQuery, strategy, limit: '3' })
      const response = await fetch(`${API}/api/policies/search?${params}`)
      if (!response.ok) throw new Error(`Policy search returned HTTP ${response.status}`)
      setRetrieval(await response.json())
    } catch (requestError) {
      setRetrieval({ error: requestError.message, results: [] })
    } finally {
      setRetrievalLoading(false)
    }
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
      <section className="retrieval" aria-live="polite" aria-labelledby="retrieval-title">
        <h3 id="retrieval-title">Policy evidence search</h3>
        <p>Server filters tenant scope and policy effective date before ranking. Vector results use offline fixture vectors, not a live model.</p>
        <label htmlFor="policy-query">Development query</label>
        <input id="policy-query" value={policyQuery} maxLength="200" onChange={e => setPolicyQuery(e.target.value)} />
        <div className="button-row">
          <button onClick={() => searchPolicies('keyword')} disabled={retrievalLoading}>{retrievalLoading ? 'Searching…' : 'Keyword search'}</button>
          <button onClick={() => searchPolicies('vector')} disabled={retrievalLoading}>{retrievalLoading ? 'Searching…' : 'Offline vector search'}</button>
        </div>
        {retrieval?.error && <p className="error">{retrieval.error}</p>}
        {retrieval && !retrieval.error && <div className="result">
          <strong>{retrieval.strategy}</strong>{retrieval.offlineOnly && <span> · offline-only</span>}
          <small> · {retrieval.embeddingModel} ({retrieval.embeddingDimensions} dimensions)</small>
          {retrieval.results.length === 0 && <p>No eligible policy evidence for this query.</p>}
          {retrieval.results.map(item => <details key={item.sourceId}>
            <summary>{item.sourceId} · score {item.score.toFixed(3)} · {item.tenantScope}</summary>
            <p>{item.text}</p><small>{item.sourcePath} · effective {item.effectiveDate}</small>
          </details>)}
        </div>}
      </section>
      <section className="analysis" aria-live="polite" aria-labelledby="analysis-title">
        <h3 id="analysis-title">Offline adapter review</h3>
        <p>The adapter receives only Spring-selected, source-cited synthetic facts. It cannot move money.</p>
        <button onClick={requestAnalysis} disabled={analysisLoading}>
          {analysisLoading ? 'Checking contract…' : 'Run deterministic adapter review'}
        </button>
        {analysis && <div className={`result state-${analysis.state}`}>
          <strong>{analysis.state}</strong><span> · {analysis.review_status}</span>
          <p>{analysis.next_step}</p>
          {analysis.missing_info?.length > 0 && <p>Missing information: {analysis.missing_info.join(', ')}</p>}
          {analysis.error && <p className="error">{analysis.error.code}: {analysis.error.message}</p>}
          {analysis.facts?.length > 0 && <ul>{analysis.facts.map(f => <li key={f.fact_id}>{f.fact_id}: {f.value} <small>({f.source_ids.join(', ')})</small></li>)}</ul>}
          <small>Response source: {analysis.source}</small>
        </div>}
      </section>
      <section className="analysis" aria-live="polite">
        <h3>Demo review note</h3>
        <p>Server-owned synthetic reviewer only — not authentication and never a financial action.</p>
        <textarea value={draftNote} maxLength="2000" onChange={e => setDraftNote(e.target.value)} placeholder="Write a synthetic review note" />
        <div className="button-row"><button onClick={saveDraft}>Save draft</button>{draft && <button onClick={approveDraft} disabled={draft.reviewStatus === 'APPROVED'}>Approve demo note</button>}</div>
        {draftError && <p className="error">{draftError}</p>}
        {draft && <p>{draft.reviewStatus} · version {draft.version} · reviewer {draft.reviewerId}</p>}
      </section>
    </section>}
  </main>
}
