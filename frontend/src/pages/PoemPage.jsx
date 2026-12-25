import { useCallback } from 'react'
import { useParams } from 'react-router'
import AddToCollection from '../components/AddToCollection'
import OwnerActions from '../components/OwnerActions'
import PoemCard from '../components/PoemCard'
import PoemNotFound from '../components/PoemNotFound'
import { ErrorMessage, Loading } from '../components/States'
import { deletePoem, getPoem } from '../services/api'
import { useApi } from '../services/useApi'
import { useAuthStore } from '../stores/authStore'

export default function PoemPage() {
  const { id } = useParams()
  const user = useAuthStore((state) => state.user)
  const load = useCallback((token) => getPoem(id, token), [id])
  const { data: poem, error, loading, reload } = useApi(load)

  // 422 is an address that cannot be a poem's, such as /poems/abc.
  const missing = error?.status === 404 || error?.status === 422

  return (
    <main className="page">
      {loading && <Loading />}
      {missing && <PoemNotFound />}
      {error && !missing && <ErrorMessage message={error.message} onRetry={reload} />}
      {poem && <PoemCard poem={poem} single />}
      {poem && poem.author.username === user?.username && (
        <OwnerActions
          editTo={`/poems/${poem.id}/edit`}
          confirmText={`Delete “${poem.title}”? This cannot be undone.`}
          onDelete={(token) => deletePoem(poem.id, token)}
          afterDelete="/"
        />
      )}
      {poem && <AddToCollection key={poem.id} poemId={poem.id} />}
    </main>
  )
}
