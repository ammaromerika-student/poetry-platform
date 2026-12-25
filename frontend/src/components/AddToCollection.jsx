import { useCallback, useState } from 'react'
import { Link } from 'react-router'
import { addPoemToCollection, getCollections } from '../services/api'
import { useApi } from '../services/useApi'
import { useSendToLogIn } from '../services/useSendToLogIn'
import { useAuthStore } from '../stores/authStore'
import { ErrorMessage, Loading } from './States'

// Lets a member put a poem in one of their collections.
function Picker({ poemId, username }) {
  const { token, logOut } = useAuthStore()
  const sendToLogIn = useSendToLogIn()
  // 100 is the most the API returns at once.
  const load = useCallback(() => getCollections({ owner: username, limit: 100 }), [username])
  const { data, error, loading, reload } = useApi(load)
  const [chosen, setChosen] = useState('')
  const [busy, setBusy] = useState(false)
  const [added, setAdded] = useState(null)
  const [addError, setAddError] = useState(null)

  if (loading) return <Loading />
  if (error) return <ErrorMessage message={error.message} onRetry={reload} />
  if (data.items.length === 0) {
    return (
      <p>
        To save this poem, first <Link to="/collections/new">create a collection</Link>.
      </p>
    )
  }

  const id = chosen || String(data.items[0].id)

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setAdded(null)
    setAddError(null)
    try {
      // Adding a poem that is already there changes nothing.
      setAdded(await addPoemToCollection(id, poemId, token))
    } catch (submitError) {
      if (submitError.status === 401) {
        logOut()
        return sendToLogIn()
      }
      setAddError(submitError.message)
    }
    setBusy(false)
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Add to collection
        <select value={id} onChange={(event) => setChosen(event.target.value)}>
          {data.items.map((collection) => (
            <option key={collection.id} value={collection.id}>
              {collection.name}
            </option>
          ))}
        </select>
      </label>
      <button type="submit" disabled={busy}>
        {busy ? 'Adding…' : 'Add'}
      </button>
      <p aria-live="polite">
        {added && (
          <>
            In <Link to={`/collections/${added.id}`}>{added.name}</Link>.
          </>
        )}
      </p>
      {addError && (
        <p className="status-error" role="alert">
          {addError}
        </p>
      )}
    </form>
  )
}

export default function AddToCollection({ poemId }) {
  const { token, user } = useAuthStore()
  const sendToLogIn = useSendToLogIn()

  return (
    <section className="collect">
      {!token && (
        <button type="button" onClick={sendToLogIn}>
          Add to collection
        </button>
      )}
      {user && <Picker poemId={poemId} username={user.username} />}
    </section>
  )
}
