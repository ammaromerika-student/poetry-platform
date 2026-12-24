import { useCallback } from 'react'
import { Link, useSearchParams } from 'react-router'
import Pagination from '../components/Pagination'
import PoemCard from '../components/PoemCard'
import { Empty, ErrorMessage, Loading } from '../components/States'
import { getPoems } from '../services/api'
import { PAGE_SIZE, usePageNumber } from '../services/paging'
import { useApi } from '../services/useApi'

export default function HomePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const q = searchParams.get('q')?.trim().slice(0, 100) ?? ''
  const page = usePageNumber()

  const load = useCallback(
    (token) => getPoems({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE, q }, token),
    [page, q],
  )
  const { data, error, loading, reload } = useApi(load)

  // A new search starts again at page 1.
  function handleSearch(event) {
    event.preventDefault()
    const text = new FormData(event.currentTarget).get('q').trim()
    setSearchParams(text ? { q: text } : {})
  }

  return (
    <main className="page">
      <h1>Poetry Platform</h1>
      <p>A place to publish, discover and collect poems.</p>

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

      {loading && <Loading />}
      {error && <ErrorMessage message={error.message} onRetry={reload} />}
      {data && (
        <>
          {data.items.map((poem) => (
            <PoemCard key={poem.id} poem={poem} />
          ))}
          {data.items.length === 0 && (
            <Empty>
              {data.total > 0 && 'There are no poems on this page.'}
              {data.total === 0 && q && 'No poems match. Try other words.'}
              {data.total === 0 && !q && (
                <>
                  No poems yet. <Link to="/poems/new">Write the first one</Link>.
                </>
              )}
            </Empty>
          )}
          <Pagination total={data.total} />
        </>
      )}
    </main>
  )
}
