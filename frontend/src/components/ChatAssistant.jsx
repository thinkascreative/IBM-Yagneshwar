import { useState, useRef, useEffect } from 'react'
import { api } from '../services/api'
import AgentStatus from './AgentStatus'
import ReactMarkdown from 'react-markdown'

function Message({ msg }) {
  const isUser = msg.role === 'user'
  return (
    <div
      style={{
        display: 'flex',
        justifyContent: isUser ? 'flex-end' : 'flex-start',
        marginBottom: 12,
      }}
    >
      <div
        style={{
          maxWidth: '75%',
          background: isUser ? 'var(--accent)' : 'var(--surface2)',
          color: isUser ? '#fff' : 'var(--text)',
          borderRadius: isUser ? '12px 12px 2px 12px' : '12px 12px 12px 2px',
          padding: '10px 14px',
          fontSize: 14,
          lineHeight: 1.6,
        }}
      >
        <ReactMarkdown>{msg.content}</ReactMarkdown>
        {msg.agent && !isUser && (
          <div style={{ marginTop: 6 }}>
            <AgentStatus activeAgent={msg.agent} intent={msg.intent} />
          </div>
        )}
        {msg.sources?.length > 0 && (
          <details style={{ marginTop: 8, fontSize: 12 }}>
            <summary style={{ cursor: 'pointer', color: 'var(--muted)' }}>
              {msg.sources.length} source{msg.sources.length > 1 ? 's' : ''} retrieved
            </summary>
            {msg.sources.map((s, i) => (
              <div key={i} style={{ marginTop: 4, padding: '6px 8px', background: 'rgba(255,255,255,.04)', borderRadius: 6 }}>
                <strong>{s.source}</strong> {s.page !== 'N/A' && `· p.${s.page}`}
                <p style={{ color: 'var(--muted)', marginTop: 2 }}>{s.excerpt}</p>
              </div>
            ))}
          </details>
        )}
      </div>
    </div>
  )
}

export default function ChatAssistant() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "👋 Hello! I'm your AI Legal Aid Assistant powered by **IBM watsonx**.\n\nI can help you with:\n- 🔍 **Legal Q&A** — ask any legal question\n- 📄 **Contract Review** — upload a contract for analysis\n- ✅ **Compliance Check** — verify regulatory compliance\n- ⚖️ **Case Research** — find relevant precedents\n\nHow can I assist you today?",
      agent: 'Conversational Assistant',
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = async () => {
    const text = input.trim()
    if (!text || loading) return
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setLoading(true)
    try {
      const { data } = await api.chat(text)
      const content = data.answer || data.summary || 'Analysis complete — see the Results panel for details.'
      setMessages(prev => [...prev, {
        role: 'assistant',
        content,
        agent: data.agent,
        intent: data.intent,
        sources: data.sources || [],
      }])
    } catch (e) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `❌ Error: ${e.response?.data?.detail || e.message}`,
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
  }

  const reset = async () => {
    await api.resetConversation()
    setMessages([{
      role: 'assistant',
      content: "Conversation reset. How can I help you?",
      agent: 'Conversational Assistant',
    }])
  }

  return (
    <div className="card flex-col" style={{ display: 'flex', height: '100%', minHeight: 480 }}>
      <div className="flex items-center justify-between" style={{ marginBottom: 12 }}>
        <h2 style={{ fontSize: 15, fontWeight: 700 }}>💬 Legal Assistant</h2>
        <button className="btn btn-ghost text-sm" onClick={reset}>Reset chat</button>
      </div>

      {/* Messages */}
      <div style={{ flex: 1, overflowY: 'auto', marginBottom: 12 }}>
        {messages.map((m, i) => <Message key={i} msg={m} />)}
        {loading && (
          <div className="flex items-center gap-2" style={{ padding: '8px 0' }}>
            <div className="spinner" />
            <span className="text-muted text-sm">Thinking…</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="flex gap-2">
        <textarea
          className="input w-full"
          placeholder="Ask a legal question… (Shift+Enter for newline)"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          rows={2}
          style={{ resize: 'none', flex: 1 }}
          disabled={loading}
        />
        <button className="btn btn-primary" onClick={send} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  )
}
