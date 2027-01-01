import { useEffect, useState } from 'react'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

type Status =
  | { kind: 'loading' }
  | { kind: 'ok'; payload: string }
  | { kind: 'error'; message: string }

export default function App() {
  const [status, setStatus] = useState<Status>({ kind: 'loading' })

  useEffect(() => {
    let cancelled = false

    async function check() {
      try {
        const res = await fetch(`${API_URL}/healthz`)
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        if (!cancelled) setStatus({ kind: 'ok', payload: JSON.stringify(data) })
      } catch (err) {
        if (!cancelled)
          setStatus({ kind: 'error', message: err instanceof Error ? err.message : String(err) })
      }
    }

    check()
    return () => { cancelled = true }
  }, [])

  return (
    <main style={{ maxWidth: '40rem', margin: '4rem auto', padding: '0 1rem', fontFamily: 'system-ui, sans-serif' }}>
      <h1>Brainly Dashboard</h1>
      <p style={{ color: '#666' }}>Hello from the dashboard.</p>
      <h2>API health</h2>
      {status.kind === 'loading' && <p>Checking…</p>}
      {status.kind === 'ok' && <p style={{ color: '#15803d' }}>API: ok — {status.payload}</p>}
      {status.kind === 'error' && <p style={{ color: '#b91c1c' }}>API: error — {status.message}</p>}
      <p style={{ color: '#888', fontSize: '0.85rem' }}>API base: {API_URL}</p>
    </main>
  )
}
