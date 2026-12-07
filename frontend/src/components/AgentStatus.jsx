const AGENT_META = {
  'Q&A RAG Agent': { color: 'badge-blue', icon: '🔍' },
  'Contract Reviewer Agent': { color: 'badge-purple', icon: '📄' },
  'Compliance Checker Agent': { color: 'badge-green', icon: '✅' },
  'Case Research Agent': { color: 'badge-yellow', icon: '⚖️' },
  'Conversational Assistant': { color: 'badge-blue', icon: '💬' },
}

export default function AgentStatus({ activeAgent, intent }) {
  const meta = AGENT_META[activeAgent] || { color: 'badge-blue', icon: '🤖' }
  if (!activeAgent) return null
  return (
    <div className="flex items-center gap-2" style={{ padding: '6px 0' }}>
      <span style={{ fontSize: 16 }}>{meta.icon}</span>
      <span className={`badge ${meta.color}`}>{activeAgent}</span>
      {intent && (
        <span className="text-muted text-sm">— intent: <code style={{ color: 'var(--accent2)' }}>{intent}</code></span>
      )}
    </div>
  )
}
