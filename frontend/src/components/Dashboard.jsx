import { useState, useEffect } from 'react'
import { api } from '../services/api'
import DocumentUpload from './DocumentUpload'
import ChatAssistant from './ChatAssistant'
import AnalysisResults from './AnalysisResults'
import Disclaimer from './Disclaimer'

const NAV_ITEMS = [
  { id: 'chat', label: '💬 Chat', title: 'Legal Assistant' },
  { id: 'upload', label: '📁 Analyze Document', title: 'Document Analysis' },
]

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('chat')
  const [result, setResult] = useState(null)
  const [agents, setAgents] = useState([])
  const [apiStatus, setApiStatus] = useState('checking')

  useEffect(() => {
    api.health()
      .then(() => setApiStatus('online'))
      .catch(() => setApiStatus('offline'))
    api.listAgents()
      .then(r => setAgents(r.data.agents || []))
      .catch(() => {})
  }, [])

  const handleDocResult = (data) => {
    setResult(data)
    // Switch to show results
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      {/* Header */}
      <header style={{
        background: 'var(--surface)',
        borderBottom: '1px solid var(--border)',
        padding: '0 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        height: 56,
        position: 'sticky', top: 0, zIndex: 10,
      }}>
        <div className="flex items-center gap-3">
          <span style={{ fontSize: 22 }}>⚖️</span>
          <div>
            <span style={{ fontWeight: 800, fontSize: 15 }}>AI Legal Aid System</span>
            <span style={{ color: 'var(--muted)', fontSize: 12, marginLeft: 8 }}>powered by IBM watsonx</span>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className={`badge ${apiStatus === 'online' ? 'badge-green' : apiStatus === 'offline' ? 'badge-red' : 'badge-yellow'}`}>
            {apiStatus === 'online' ? '● Online' : apiStatus === 'offline' ? '● Offline' : '● Connecting…'}
          </span>
        </div>
      </header>

      <div style={{ display: 'flex', flex: 1 }}>
        {/* Sidebar */}
        <aside style={{
          width: 220,
          background: 'var(--surface)',
          borderRight: '1px solid var(--border)',
          padding: '16px 12px',
          display: 'flex',
          flexDirection: 'column',
          gap: 4,
          flexShrink: 0,
        }}>
          <p className="text-muted text-sm" style={{ padding: '4px 8px', marginBottom: 4, fontWeight: 600, letterSpacing: '.06em', textTransform: 'uppercase' }}>Navigation</p>
          {NAV_ITEMS.map(item => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              style={{
                background: activeTab === item.id ? 'rgba(79,142,247,.12)' : 'transparent',
                color: activeTab === item.id ? 'var(--accent)' : 'var(--text)',
                border: 'none',
                borderRadius: 8,
                padding: '9px 12px',
                textAlign: 'left',
                cursor: 'pointer',
                fontSize: 13,
                fontWeight: activeTab === item.id ? 600 : 400,
                width: '100%',
              }}
            >
              {item.label}
            </button>
          ))}

          <div style={{ marginTop: 'auto', borderTop: '1px solid var(--border)', paddingTop: 16 }}>
            <p className="text-muted text-sm" style={{ padding: '4px 8px', marginBottom: 8, fontWeight: 600, letterSpacing: '.06em', textTransform: 'uppercase' }}>Agents</p>
            {agents.map(a => (
              <div key={a.intent} style={{ padding: '5px 8px', fontSize: 12 }}>
                <span className="badge badge-blue" style={{ marginRight: 6, fontSize: 10 }}>{a.intent}</span>
                <span className="text-muted">{a.name}</span>
              </div>
            ))}
          </div>
        </aside>

        {/* Main content */}
        <main style={{ flex: 1, padding: 24, display: 'flex', flexDirection: 'column', gap: 20, maxWidth: 1100, margin: '0 auto', width: '100%' }}>
          <div style={{ marginBottom: 4 }}>
            <h1 style={{ fontSize: 20, fontWeight: 800 }}>{NAV_ITEMS.find(n => n.id === activeTab)?.title}</h1>
            <p className="text-muted text-sm">IBM watsonx Granite · Multi-Agent Legal Aid System</p>
          </div>

          <Disclaimer />

          {activeTab === 'chat' && (
            <div style={{ flex: 1 }}>
              <ChatAssistant />
            </div>
          )}

          {activeTab === 'upload' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
              <DocumentUpload onResult={handleDocResult} />
              <AnalysisResults result={result} />
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
