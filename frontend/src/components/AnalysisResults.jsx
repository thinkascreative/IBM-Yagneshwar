import Disclaimer from './Disclaimer'

function RiskBadge({ severity }) {
  const map = { HIGH: 'badge-red', MEDIUM: 'badge-yellow', LOW: 'badge-green' }
  return <span className={`badge ${map[severity?.toUpperCase()] || 'badge-blue'}`}>{severity}</span>
}

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: 20 }}>
      <h3 style={{ fontSize: 13, fontWeight: 700, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '.06em', marginBottom: 8 }}>{title}</h3>
      {children}
    </div>
  )
}

function ContractReviewResults({ data }) {
  const risks = data.risk_analysis?.risks || []
  const clauses = data.clause_extraction?.key_clauses || []
  const structural = data.structural_review || {}

  return (
    <>
      <Section title="Plain-English Summary">
        <p style={{ lineHeight: 1.7 }}>{data.summary || 'No summary available.'}</p>
      </Section>

      {risks.length > 0 && (
        <Section title={`⚠️ Risks Found (${risks.length})`}>
          <div className="flex-col gap-2" style={{ display: 'flex' }}>
            {risks.map((r, i) => (
              <div key={i} style={{ background: 'var(--surface2)', borderRadius: 8, padding: '10px 14px', borderLeft: `3px solid ${r.severity === 'HIGH' ? 'var(--danger)' : r.severity === 'MEDIUM' ? 'var(--warning)' : 'var(--success)'}` }}>
                <div className="flex items-center gap-2" style={{ marginBottom: 4 }}>
                  <RiskBadge severity={r.severity} />
                  <strong style={{ fontSize: 13 }}>{r.description}</strong>
                </div>
                <p className="text-muted text-sm">{r.clause}</p>
                {r.recommendation && <p style={{ marginTop: 4, color: 'var(--accent)', fontSize: 12 }}>💡 {r.recommendation}</p>}
              </div>
            ))}
          </div>
        </Section>
      )}

      {clauses.length > 0 && (
        <Section title="Key Clauses">
          <ul style={{ paddingLeft: 18, lineHeight: 2 }}>
            {clauses.map((c, i) => <li key={i} style={{ fontSize: 13 }}>{typeof c === 'string' ? c : JSON.stringify(c)}</li>)}
          </ul>
        </Section>
      )}

      {structural.missing_clauses?.length > 0 && (
        <Section title="Missing Standard Clauses">
          <ul style={{ paddingLeft: 18, lineHeight: 2 }}>
            {structural.missing_clauses.map((c, i) => <li key={i} style={{ color: 'var(--warning)', fontSize: 13 }}>{c}</li>)}
          </ul>
        </Section>
      )}
    </>
  )
}

function ComplianceResults({ data }) {
  const analysis = data.analysis || {}
  const findings = analysis.findings || []
  const scoreColor = analysis.overall_score >= 75 ? 'var(--success)' : analysis.overall_score >= 50 ? 'var(--warning)' : 'var(--danger)'

  return (
    <>
      <Section title="Compliance Score">
        <div className="flex items-center gap-3">
          <div style={{ fontSize: 36, fontWeight: 800, color: scoreColor }}>{analysis.overall_score ?? '—'}<span style={{ fontSize: 16 }}>/100</span></div>
          <div>
            <span className={`badge ${analysis.overall_status === 'COMPLIANT' ? 'badge-green' : analysis.overall_status === 'NON_COMPLIANT' ? 'badge-red' : 'badge-yellow'}`}>{analysis.overall_status || 'UNKNOWN'}</span>
            <p className="text-muted text-sm" style={{ marginTop: 4 }}>{data.regulation} Compliance</p>
          </div>
        </div>
      </Section>

      <Section title="Summary">
        <p style={{ lineHeight: 1.7 }}>{analysis.summary || '—'}</p>
      </Section>

      {findings.length > 0 && (
        <Section title={`Findings (${findings.length})`}>
          <div className="flex-col gap-2" style={{ display: 'flex' }}>
            {findings.map((f, i) => (
              <div key={i} style={{ background: 'var(--surface2)', borderRadius: 8, padding: '10px 14px' }}>
                <div className="flex items-center gap-2" style={{ marginBottom: 4 }}>
                  <span className={`badge ${f.status === 'COMPLIANT' ? 'badge-green' : f.status === 'NON-COMPLIANT' ? 'badge-red' : 'badge-yellow'}`}>{f.status}</span>
                  <strong style={{ fontSize: 13 }}>{f.area}</strong>
                </div>
                <p style={{ fontSize: 13 }}>{f.finding}</p>
                {f.recommendation && <p style={{ marginTop: 4, color: 'var(--accent)', fontSize: 12 }}>💡 {f.recommendation}</p>}
              </div>
            ))}
          </div>
        </Section>
      )}

      {analysis.critical_gaps?.length > 0 && (
        <Section title="Critical Gaps">
          <ul style={{ paddingLeft: 18, lineHeight: 2 }}>
            {analysis.critical_gaps.map((g, i) => <li key={i} style={{ color: 'var(--danger)', fontSize: 13 }}>{g}</li>)}
          </ul>
        </Section>
      )}
    </>
  )
}

function CaseResearchResults({ data }) {
  const research = data.research || {}
  const cases = research.relevant_cases || []

  return (
    <>
      <Section title="Current Legal Landscape">
        <p style={{ lineHeight: 1.7 }}>{research.current_landscape || '—'}</p>
      </Section>

      {cases.length > 0 && (
        <Section title={`Relevant Cases (${cases.length})`}>
          <div className="flex-col gap-3" style={{ display: 'flex' }}>
            {cases.map((c, i) => (
              <div key={i} style={{ background: 'var(--surface2)', borderRadius: 8, padding: '12px 14px' }}>
                <div className="flex items-center gap-2" style={{ marginBottom: 4 }}>
                  <span className="badge badge-purple">{c.year} · {c.court}</span>
                  <strong style={{ fontSize: 13 }}>{c.name}</strong>
                </div>
                <p style={{ fontSize: 13, marginBottom: 4 }}><strong>Key ruling:</strong> {c.key_ruling}</p>
                <p className="text-muted text-sm">{c.relevance}</p>
              </div>
            ))}
          </div>
        </Section>
      )}

      {research.legal_principles?.length > 0 && (
        <Section title="Legal Principles">
          <ul style={{ paddingLeft: 18, lineHeight: 2 }}>
            {research.legal_principles.map((p, i) => <li key={i} style={{ fontSize: 13 }}>{p}</li>)}
          </ul>
        </Section>
      )}
    </>
  )
}

function RAGResults({ data }) {
  return (
    <>
      <Section title="Answer">
        <p style={{ lineHeight: 1.7 }}>{data.answer || '—'}</p>
      </Section>
      {data.sources?.length > 0 && (
        <Section title={`Sources (${data.sources.length})`}>
          {data.sources.map((s, i) => (
            <div key={i} style={{ background: 'var(--surface2)', borderRadius: 8, padding: '8px 12px', marginBottom: 6, fontSize: 12 }}>
              <strong>{s.source}</strong>{s.page !== 'N/A' ? ` · p.${s.page}` : ''}
              <p className="text-muted" style={{ marginTop: 2 }}>{s.excerpt}</p>
            </div>
          ))}
        </Section>
      )}
    </>
  )
}

export default function AnalysisResults({ result }) {
  if (!result) return (
    <div className="card" style={{ color: 'var(--muted)', textAlign: 'center', padding: 40 }}>
      <p style={{ fontSize: 32, marginBottom: 12 }}>📋</p>
      <p>Upload a document or ask a question to see analysis results here.</p>
    </div>
  )

  const intentMap = {
    CONTRACT_REVIEW: ContractReviewResults,
    COMPLIANCE_CHECK: ComplianceResults,
    CASE_RESEARCH: CaseResearchResults,
    RAG_QA: RAGResults,
  }

  const ResultComponent = intentMap[result.intent]

  return (
    <div className="card flex-col" style={{ display: 'flex', gap: 16 }}>
      <div className="flex items-center justify-between">
        <h2 style={{ fontSize: 15, fontWeight: 700 }}>📋 Analysis Results</h2>
        {result.agent && <span className="badge badge-blue">{result.agent}</span>}
      </div>

      {result.filename && (
        <div style={{ fontSize: 12, color: 'var(--muted)' }}>
          📄 {result.filename} · {result.pages} page{result.pages !== 1 ? 's' : ''} · {result.chunks_ingested} chunks indexed
        </div>
      )}

      {ResultComponent ? (
        <ResultComponent data={result} />
      ) : (
        <p style={{ lineHeight: 1.7 }}>{result.answer || result.summary || JSON.stringify(result, null, 2)}</p>
      )}

      {result.disclaimer && <Disclaimer text={result.disclaimer} />}
    </div>
  )
}
