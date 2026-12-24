import { useCallback } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import PoemForm from '../components/PoemForm'
import PoemNotFound from '../components/PoemNotFound'
import { ErrorMessage, Loading } from '../components/States'
import { getPoem, updatePoem } from '../services/api'
import { useApi } from '../services/useApi'
import { useAuthStore } from '../stores/authStore'

// Only shown inside ProtectedRoute, so there is always a user.
export default function EditPoemPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const user = useAuthStore((state) => state.user)
  const load = useCallback((token) => getPoem(id, token), [id])
  const { data: poem, error, loading, reload } = useApi(load)

  const missing = error?.status === 404 || error?.status === 422
  const mine = poem?.author.username === user.username

  async function save(fields, token) {
    await updatePoem(id, fields, token)
    navigate(`/poems/${id}`, { replace: true })
  }

  return (
    <main className="page">
      {loading && <Loading />}
      {missing && <PoemNotFound />}
      {error && !missing && <ErrorMessage message={error.message} onRetry={reload} />}
      {poem && !mine && (
        <>
          <h1>This poem is not yours</h1>
          <p>
            Only its author can edit it. <Link to={`/poems/${id}`}>Read the poem</Link>.
          </p>
        </>
      )}
      {mine && (
        <>
          <h1>Edit poem</h1>
          <PoemForm
            key={poem.id}
            poem={poem}
            submitLabel="Save"
            cancelTo={`/poems/${id}`}
            onSave={save}
          />
        </>
      )}
    </main>
  )
}
