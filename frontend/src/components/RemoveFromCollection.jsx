import { useState } from 'react'
import { removePoemFromCollection } from '../services/api'
import { useSendToLogIn } from '../services/useSendToLogIn'
import { useAuthStore } from '../stores/authStore'

export default function RemoveFromCollection({ collectionId, poem, onRemoved }) {
  const { token, logOut } = useAuthStore()
  const sendToLogIn = useSendToLogIn()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function remove() {
    setBusy(true)
    setError(null)
    try {
      await removePoemFromCollection(collectionId, poem.id, token)
      onRemoved()
    } catch (removeError) {
      if (removeError.status === 401) {
        logOut()
        return sendToLogIn()
      }
      setError(removeError.message)
      setBusy(false)
    }
  }

  return (
    <div className="remove">
      <button type="button" className="danger" onClick={remove} disabled={busy}>
        {busy ? 'Removing…' : `Remove “${poem.title}”`}
      </button>
      {error && (
        <p className="status-error" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}
