export default function Disclaimer({ text }) {
  return (
    <div className="disclaimer">
      {text || '⚠️ This system provides legal information only, not legal advice. Always consult a qualified, licensed attorney for your specific legal situation.'}
    </div>
  )
}
