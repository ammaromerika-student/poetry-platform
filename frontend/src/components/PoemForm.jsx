import { useState } from 'react'
import { Link, useLocation } from 'react-router'
import { useAuthStore } from '../stores/authStore'

// The form for writing and for editing a poem. The limits match the API's.
// `onSave` gets { title, body } and the token.
export default function PoemForm({ poem, submitLabel, cancelTo, onSave }) {
  const { token, user, logOut } = useAuthStore()
  const { pathname } = useLocation()
  // Where the text is put aside if the log in expires while saving.
  const draftKey = `poetry.draft.${user.username}.${pathname}`
  const [fields, setFields] = useState(
    () =>
      JSON.parse(sessionStorage.getItem(draftKey)) ?? {
        title: poem?.title ?? '',
        body: poem?.body ?? '',
      },
  )
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  function handleChange(event) {
    const { name, value } = event.target
    setFields((previous) => ({ ...previous, [name]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError(null)
    try {
      await onSave(fields, token)
      sessionStorage.removeItem(draftKey)
    } catch (saveError) {
      if (saveError.status === 401) {
        // Logging in again returns to this page, with the text still here.
        sessionStorage.setItem(draftKey, JSON.stringify(fields))
        logOut()
        return
      }
      setError(saveError.message)
      setBusy(false)
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Title
        <input
          name="title"
          value={fields.title}
          onChange={handleChange}
          maxLength={200}
          required
        />
      </label>
      <label>
        Poem
        <textarea
          name="body"
          value={fields.body}
          onChange={handleChange}
          rows={12}
          maxLength={1000}
          required
        />
        <small>{fields.body.length} of 1000 characters</small>
      </label>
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
    </form>
  )
}
