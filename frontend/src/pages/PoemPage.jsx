import { useCallback } from 'react'
import { Link, useParams } from 'react-router'
import PoemCard from '../components/PoemCard'
import { ErrorMessage, Loading } from '../components/States'
import { getPoem } from '../services/api'
import { useApi } from '../services/useApi'

export default function PoemPage() {
  const { id } = useParams()
  const load = useCallback((token) => getPoem(id, token), [id])
  const { data: poem, error, loading, reload } = useApi(load)

  // 422 is an address that cannot be a poem's, such as /poems/abc.
  const missing = error?.status === 404 || error?.status === 422

  return (
    <main className="page">
      {loading && <Loading />}
      {missing && (
        <>
          <h1>Poem not found</h1>
          <p>
            It may have been deleted. <Link to="/">See all poems</Link>.
          </p>
        </>
      )}
      {error && !missing && <ErrorMessage message={error.message} onRetry={reload} />}
      {poem && <PoemCard poem={poem} single />}
    </main>
  )
}
