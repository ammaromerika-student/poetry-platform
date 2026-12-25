import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { useSendToLogIn } from '../services/useSendToLogIn'
import { useAuthStore } from '../stores/authStore'

// Edit and Delete, shown to the owner. The API checks ownership too.
// `onDelete` gets the token; `afterDelete` is the address to go to next.
export default function OwnerActions({ editTo, confirmText, onDelete, afterDelete }) {
  const { token, logOut } = useAuthStore()
  const navigate = useNavigate()
  const sendToLogIn = useSendToLogIn()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleDelete() {
    if (!window.confirm(confirmText)) return
    setBusy(true)
    setError(null)
    try {
      await onDelete(token)
      navigate(afterDelete, { replace: true })
    } catch (deleteError) {
      if (deleteError.status === 401) {
        logOut()
        return sendToLogIn()
      }
      setError(deleteError.message)
      setBusy(false)
    }
  }

  return (
    <>
      <div className="actions">
        <Link to={editTo}>Edit</Link>
        <button type="button" className="danger" onClick={handleDelete} disabled={busy}>
          {busy ? 'Deleting…' : 'Delete'}
        </button>
      </div>
      {error && (
        <p className="status-error" role="alert">
          {error}
        </p>
      )}
    </>
  )
}
