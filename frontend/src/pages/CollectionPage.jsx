import { useCallback } from 'react'
import { Link, useParams } from 'react-router'
import CollectionNotFound from '../components/CollectionNotFound'
import OwnerActions from '../components/OwnerActions'
import PagedList from '../components/PagedList'
import PoemCard from '../components/PoemCard'
import RemoveFromCollection from '../components/RemoveFromCollection'
import { ErrorMessage, Loading } from '../components/States'
import { deleteCollection, getCollection, getCollectionPoems } from '../services/api'
import { PAGE_SIZE, usePageNumber } from '../services/paging'
import { useApi } from '../services/useApi'
import { useAuthStore } from '../stores/authStore'

export default function CollectionPage() {
  const { id } = useParams()
  const user = useAuthStore((state) => state.user)
  const page = usePageNumber()

  const loadCollection = useCallback(() => getCollection(id), [id])
  const { data: collection, error, loading, reload } = useApi(loadCollection)
  const loadPoems = useCallback(
    (token) =>
      getCollectionPoems(id, { limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE }, token),
    [id, page],
  )

  // 422 is an address that cannot be a collection's, such as /collections/abc.
  const missing = error?.status === 404 || error?.status === 422
  const mine = collection && collection.owner.username === user?.username

  return (
    <main className="page">
      {loading && <Loading />}
      {missing && <CollectionNotFound />}
      {error && !missing && <ErrorMessage message={error.message} onRetry={reload} />}
      {collection && (
        <>
          <header className="profile">
            <h1>{collection.name}</h1>
            <p>
              by{' '}
              <Link to={`/users/${collection.owner.username}`}>{collection.owner.username}</Link>
            </p>
            {collection.description && <p className="description">{collection.description}</p>}
            {mine && (
              <OwnerActions
                editTo={`/collections/${collection.id}/edit`}
                confirmText={`Delete “${collection.name}”? Its poems are kept.`}
                onDelete={(token) => deleteCollection(collection.id, token)}
                afterDelete="/collections"
              />
            )}
          </header>
          <PagedList
            load={loadPoems}
            empty={
              mine ? (
                <>
                  No poems here yet. <Link to="/">Find one to add</Link>.
                </>
              ) : (
                'No poems here yet.'
              )
            }
            renderItem={(poem, reloadPoems) => (
              <div key={poem.id}>
                <PoemCard poem={poem} />
                {mine && (
                  <RemoveFromCollection
                    collectionId={collection.id}
                    poem={poem}
                    onRemoved={reloadPoems}
                  />
                )}
              </div>
            )}
          />
        </>
      )}
    </main>
  )
}
