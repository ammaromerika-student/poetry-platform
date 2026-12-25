import { useCallback } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import CollectionList from '../components/CollectionList'
import PoemList from '../components/PoemList'
import ProfileSummary from '../components/ProfileSummary'
import { ErrorMessage, Loading } from '../components/States'
import { getCollections, getPoems, getUser } from '../services/api'
import { PAGE_SIZE, usePageNumber } from '../services/paging'
import { useApi } from '../services/useApi'
import { useAuthStore } from '../stores/authStore'

export default function ProfilePage() {
  const { username } = useParams()
  const user = useAuthStore((state) => state.user)
  const page = usePageNumber()
  const [searchParams] = useSearchParams()
  const showCollections = searchParams.get('tab') === 'collections'

  const loadProfile = useCallback((token) => getUser(username, token), [username])
  const { data: profile, error, loading, reload } = useApi(loadProfile)
  const loadPoems = useCallback(
    (token) =>
      getPoems({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE, author: username }, token),
    [username, page],
  )

  const loadCollections = useCallback(
    () =>
      getCollections({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE, owner: username }),
    [username, page],
  )

  const mine = profile && profile.username === user?.username

  return (
    <main className="page">
      {loading && <Loading />}
      {error?.status === 404 && (
        <>
          <h1>User not found</h1>
          <p>
            There is no user with that name. <Link to="/">See all poems</Link>.
          </p>
        </>
      )}
      {error && error.status !== 404 && (
        <ErrorMessage message={error.message} onRetry={reload} />
      )}
      {profile && (
        <>
          <ProfileSummary profile={profile} />
          <nav className="tabs" aria-label="Poems and collections">
            <Link to={{ search: '' }} aria-current={showCollections ? undefined : 'page'}>
              Poems
            </Link>
            <Link
              to={{ search: 'tab=collections' }}
              aria-current={showCollections ? 'page' : undefined}
            >
              Collections
            </Link>
          </nav>
          {showCollections ? (
            <CollectionList
              load={loadCollections}
              empty={
                mine ? (
                  <>
                    You have no collections. <Link to="/collections/new">Create one</Link>.
                  </>
                ) : (
                  `${profile.username} has no collections yet.`
                )
              }
            />
          ) : (
            <PoemList
              load={loadPoems}
              empty={
                mine ? (
                  <>
                    You have not written any poems. <Link to="/poems/new">Write one</Link>.
                  </>
                ) : (
                  `${profile.username} has not written any poems yet.`
                )
              }
            />
          )}
        </>
      )}
    </main>
  )
}
