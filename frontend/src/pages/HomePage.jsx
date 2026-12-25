import { useCallback } from 'react'
import { Link, Navigate, useSearchParams } from 'react-router'
import PoemList from '../components/PoemList'
import { getFeed, getPoems } from '../services/api'
import { PAGE_SIZE, usePageNumber } from '../services/paging'
import { useAuthStore } from '../stores/authStore'

function AllPoems() {
  const [searchParams, setSearchParams] = useSearchParams()
  const q = searchParams.get('q')?.trim().slice(0, 100) ?? ''
  const page = usePageNumber()

  const load = useCallback(
    (token) => getPoems({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE, q }, token),
    [page, q],
  )

  // A new search starts again at page 1.
  function handleSearch(event) {
    event.preventDefault()
    const text = new FormData(event.currentTarget).get('q').trim()
    setSearchParams(text ? { q: text } : {})
  }

  return (
    <>
      <form className="search" role="search" onSubmit={handleSearch}>
        {/* The key refills the box when Back or Forward changes the search. */}
        <input
          key={q}
          name="q"
          type="search"
          defaultValue={q}
          maxLength={100}
          aria-label="Search poems"
          placeholder="Search poems"
        />
        <button type="submit">Search</button>
      </form>
      {q && (
        <p>
          Results for “{q}”. <Link to="/">Show all poems</Link>
        </p>
      )}
      <PoemList
        load={load}
        empty={
          q ? (
            'No poems match. Try other words.'
          ) : (
            <>
              No poems yet. <Link to="/poems/new">Write the first one</Link>.
            </>
          )
        }
      />
    </>
  )
}

// Poems by the users the member follows. A visitor is sent to log in.
function Following() {
  const token = useAuthStore((state) => state.token)
  const page = usePageNumber()
  const load = useCallback(
    (currentToken) =>
      getFeed({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE }, currentToken),
    [page],
  )

  if (!token) return <Navigate to="/login" replace state={{ from: '/?tab=following' }} />

  return (
    <PoemList
      load={load}
      empty={
        <>
          Nothing here yet. Open a poet’s name on <Link to="/">any poem</Link> to follow them.
        </>
      }
    />
  )
}

export default function HomePage() {
  const [searchParams] = useSearchParams()
  const following = searchParams.get('tab') === 'following'

  return (
    <main className="page">
      <h1>Poetry Platform</h1>
      <p>A place to publish, discover and collect poems.</p>

      <nav className="tabs" aria-label="Poems">
        <Link to="/" aria-current={following ? undefined : 'page'}>
          All
        </Link>
        <Link to="/?tab=following" aria-current={following ? 'page' : undefined}>
          Following
        </Link>
      </nav>

      {following ? <Following /> : <AllPoems />}
    </main>
  )
}
