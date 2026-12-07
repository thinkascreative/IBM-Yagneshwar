import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { api } from '../services/api'

const TASKS = [
  { value: 'review', label: '📄 Contract Review' },
  { value: 'compliance', label: '✅ Compliance Check' },
  { value: 'research', label: '⚖️ Case Research' },
  { value: 'summary', label: '📝 Summarize' },
]

const REGULATIONS = ['GDPR', 'HIPAA', 'CCPA', 'SOX', 'PCI-DSS', 'ADA', 'FCRA', 'COPPA']

export default function DocumentUpload({ onResult }) {
  const [task, setTask] = useState('review')
  const [regulation, setRegulation] = useState('GDPR')
  const [loading, setLoading] = useState(false)
  const [fileName, setFileName] = useState(null)
  const [error, setError] = useState(null)

  const onDrop = useCallback(async (accepted) => {
    if (!accepted.length) return
    const file = accepted[0]
    setFileName(file.name)
    setError(null)
    setLoading(true)
    try {
      const { data } = await api.uploadDocument(file, task, regulation)
      onResult(data)
    } catch (e) {
      setError(e.response?.data?.detail || e.message || 'Upload failed')
    } finally {
      setLoading(false)
    }
  }, [task, regulation, onResult])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'], 'text/plain': ['.txt'] },
    multiple: false,
    disabled: loading,
  })

  return (
    <div className="card flex-col gap-3" style={{ display: 'flex' }}>
      <h2 style={{ fontSize: 15, fontWeight: 700 }}>📁 Upload Legal Document</h2>

      <div className="flex gap-3">
        <div className="flex-col" style={{ display: 'flex', flex: 1 }}>
          <label className="text-muted text-sm" style={{ marginBottom: 4 }}>Analysis Task</label>
          <select className="input" value={task} onChange={e => setTask(e.target.value)}>
            {TASKS.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
        </div>
        <div className="flex-col" style={{ display: 'flex', flex: 1 }}>
          <label className="text-muted text-sm" style={{ marginBottom: 4 }}>Regulation (for compliance)</label>
          <select className="input" value={regulation} onChange={e => setRegulation(e.target.value)}>
            {REGULATIONS.map(r => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
      </div>

      <div
        {...getRootProps()}
        style={{
          border: `2px dashed ${isDragActive ? 'var(--accent)' : 'var(--border)'}`,
          borderRadius: 'var(--radius)',
          padding: '32px 16px',
          textAlign: 'center',
          cursor: loading ? 'not-allowed' : 'pointer',
          background: isDragActive ? 'rgba(79,142,247,.06)' : 'var(--surface2)',
          transition: 'all .15s',
        }}
      >
        <input {...getInputProps()} />
        {loading ? (
          <div className="flex items-center gap-2" style={{ justifyContent: 'center' }}>
            <div className="spinner" />
            <span>Analysing <strong>{fileName}</strong>…</span>
          </div>
        ) : (
          <>
            <div style={{ fontSize: 32, marginBottom: 8 }}>⬆️</div>
            <p>{isDragActive ? 'Drop it here!' : 'Drag & drop a PDF, DOCX, or TXT file'}</p>
            <p className="text-muted text-sm" style={{ marginTop: 4 }}>or click to browse</p>
            {fileName && !loading && <p style={{ marginTop: 8, color: 'var(--success)' }}>✓ {fileName}</p>}
          </>
        )}
      </div>

      {error && (
        <div style={{ color: 'var(--danger)', fontSize: 13 }}>⚠️ {error}</div>
      )}
    </div>
  )
}
