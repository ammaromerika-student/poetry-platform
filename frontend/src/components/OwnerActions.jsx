import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { deletePoem } from '../services/api'
import { useAuthStore } from '../stores/authStore'

// Edit and Delete, shown to a poem's author. The API checks ownership too.
export default function OwnerActions({ poem }) {
  const { token, logOut } = useAuthStore()
  const navigate = useNavigate()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleDelete() {
    if (!window.confirm(`Delete “${poem.title}”? This cannot be undone.`)) return
    setBusy(true)
    setError(null)
    try {
      await deletePoem(poem.id, token)
      navigate('/', { replace: true })
    } catch (deleteError) {
      if (deleteError.status === 401) {
        logOut()
        return
      }
      setError(deleteError.message)
      setBusy(false)
    }
  }

  return (
    <>
      <div className="actions">
        <Link to={`/poems/${poem.id}/edit`}>Edit</Link>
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
