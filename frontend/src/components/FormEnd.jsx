import { Link } from 'react-router'

// The error, save button and cancel link at the end of a form.
export default function FormEnd({ busy, error, submitLabel, cancelTo }) {
  return (
    <>
      {error && (
        <p className="status-error" role="alert">
          {error}
        </p>
      )}
      <div className="actions">
        <button type="submit" disabled={busy}>
          {busy ? 'Saving…' : submitLabel}
        </button>
        <Link to={cancelTo}>Cancel</Link>
      </div>
    </>
  )
}
