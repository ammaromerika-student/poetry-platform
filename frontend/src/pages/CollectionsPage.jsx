import { useCallback } from 'react'
import { Link } from 'react-router'
import CollectionList from '../components/CollectionList'
import { getCollections } from '../services/api'
import { PAGE_SIZE, usePageNumber } from '../services/paging'
import { useAuthStore } from '../stores/authStore'

export default function CollectionsPage() {
  const token = useAuthStore((state) => state.token)
  const page = usePageNumber()
  const load = useCallback(
    () => getCollections({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE }),
    [page],
  )

  return (
    <main className="page">
      <h1>Collections</h1>
      <p>Poems gathered by readers.</p>
      {token && (
        <div className="actions">
          <Link to="/collections/new">New collection</Link>
        </div>
      )}
      <CollectionList
        load={load}
        empty={
          <>
            No collections yet. <Link to="/collections/new">Create the first one</Link>.
          </>
        }
      />
    </main>
  )
}
