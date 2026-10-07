import { useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080'

const syntheticCase = {
  caseId: 'CASE-DEMO-001',
  amountMinor: 12500,
  currency: 'USD',
  paymentStatus: 'FAILED',
  failureCode: 'PROCESSOR_TIMEOUT',
}

export default function MockAnalysis() {
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function investigate() {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(`${API_BASE_URL}/api/investigations/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(syntheticCase),
      })

      if (!response.ok) {
        throw new Error(`Spring API returned ${response.status}`)
      }

      setResult(await response.json())
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <p className="eyebrow">Synthetic data only</p>
      <h1>Payment Investigation Workbench</h1>
      <p className="intro">
        Trace a failed demo payment through Spring to a deterministic Python analyst.
        This workflow cannot move money and makes no paid AI calls.
      </p>

      <section aria-labelledby="case-heading">
        <h2 id="case-heading">{syntheticCase.caseId}</h2>
        <dl>
          <div><dt>Status</dt><dd>{syntheticCase.paymentStatus}</dd></div>
          <div><dt>Failure</dt><dd>{syntheticCase.failureCode}</dd></div>
          <div><dt>Amount</dt><dd>$125.00 USD</dd></div>
        </dl>
        <button onClick={investigate} disabled={loading}>
          {loading ? 'Investigating…' : 'Investigate synthetic case'}
        </button>
      </section>

      {error && <p className="error" role="alert">{error}</p>}

      {result && (
        <section className="result" aria-live="polite">
          <p className="eyebrow">{result.source}</p>
          <h2>{result.recommendation}</h2>
          <p>{result.summary}</p>
          <ul>{result.evidence.map((item) => <li key={item}>{item}</li>)}</ul>
        </section>
      )}
    </div>
  )
}
