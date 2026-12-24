// What a view shows while it has nothing else: loading, an error or an empty list.

export function Loading() {
  return (
    <section className="status" aria-live="polite">
      <p>Loading…</p>
    </section>
  )
}

export function ErrorMessage({ message, onRetry }) {
  return (
    <section className="status" role="alert">
      <p className="status-error">{message}</p>
      <button type="button" onClick={onRetry}>
        Try again
      </button>
    </section>
  )
}

// The children say what to do next.
export function Empty({ children }) {
  return (
    <section className="status">
      <p>{children}</p>
    </section>
  )
}
