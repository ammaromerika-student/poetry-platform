import { useCallback } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import CollectionForm from '../components/CollectionForm'
import CollectionNotFound from '../components/CollectionNotFound'
import { ErrorMessage, Loading } from '../components/States'
import { getCollection, updateCollection } from '../services/api'
import { useApi } from '../services/useApi'
import { useAuthStore } from '../stores/authStore'

// Only shown inside ProtectedRoute, so there is always a user.
export default function EditCollectionPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const user = useAuthStore((state) => state.user)
  const load = useCallback(() => getCollection(id), [id])
  const { data: collection, error, loading, reload } = useApi(load)

  const missing = error?.status === 404 || error?.status === 422
  const mine = collection?.owner.username === user.username

  async function save(fields, token) {
    await updateCollection(id, fields, token)
    navigate(`/collections/${id}`, { replace: true })
  }

  return (
    <main className="page">
      {loading && <Loading />}
      {missing && <CollectionNotFound />}
      {error && !missing && <ErrorMessage message={error.message} onRetry={reload} />}
      {collection && !mine && (
        <>
          <h1>This collection is not yours</h1>
          <p>
            Only its owner can edit it. <Link to={`/collections/${id}`}>See the collection</Link>.
          </p>
        </>
      )}
      {mine && (
        <>
          <h1>Edit collection</h1>
          <CollectionForm
            key={collection.id}
            collection={collection}
            submitLabel="Save"
            cancelTo={`/collections/${id}`}
            onSave={save}
          />
        </>
      )}
    </main>
  )
}
