import { useState } from 'react'
import { Navigate, useLocation } from 'react-router'
import { useAuthStore } from '../stores/authStore'

// The shared part of the log in and register pages: sending, errors and redirect.
export default function AuthForm({ title, submitLabel, busyLabel, onSubmit, children }) {
  const user = useAuthStore((state) => state.user)
  const location = useLocation()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  // Covers both a successful submit and a visitor who is already signed in.
  // "from" is the protected page that sent the visitor here, if any.
  if (user) return <Navigate to={location.state?.from ?? '/'} replace />

  async function handleSubmit(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError(null)
    try {
      await onSubmit(fields)
    } catch (submitError) {
      setError(submitError.message)
      setBusy(false)
    }
  }

  return (
    <main className="page">
      <h1>{title}</h1>
      <form className="form" onSubmit={handleSubmit}>
        {children}
        {error && (
          <p className="status-error" role="alert">
            {error}
          </p>
        )}
        <button type="submit" disabled={busy}>
          {busy ? busyLabel : submitLabel}
        </button>
      </form>
    </main>
  )
}
