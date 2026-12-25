import { useState } from 'react'
import { useLocation } from 'react-router'
import { useAuthStore } from '../stores/authStore'

// The state of a form that saves to the API: its fields, sending and errors.
// `onSave` gets the fields and the token. Only used on pages that need a log in.
export function useSaveForm(initialFields, onSave) {
  const { token, user, logOut } = useAuthStore()
  const { pathname } = useLocation()
  // Where the text is put aside if the log in expires while saving.
  const draftKey = `poetry.draft.${user.username}.${pathname}`
  const [fields, setFields] = useState(
    () => JSON.parse(sessionStorage.getItem(draftKey)) ?? initialFields,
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

  return { fields, handleChange, handleSubmit, busy, error }
}
