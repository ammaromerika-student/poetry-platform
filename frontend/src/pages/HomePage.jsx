import { useEffect } from 'react'
import { useHealthStore } from '../stores/healthStore'

export default function HomePage() {
  const { status, error, checkHealth } = useHealthStore()

  useEffect(() => {
    checkHealth()
  }, [checkHealth])

  return (
    <main className="page">
      <h1>Poetry Platform</h1>
      <p>A place to publish, discover and collect poems.</p>

      <section className="status" aria-live="polite">
        {status === 'loading' && <p>Checking the server…</p>}
        {status === 'ok' && <p className="status-ok">The server and database are running.</p>}
        {status === 'error' && (
          <>
            <p className="status-error">{error}</p>
            <button type="button" onClick={checkHealth}>
              Try again
            </button>
          </>
        )}
      </section>
    </main>
  )
}
