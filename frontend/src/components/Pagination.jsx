import { Link, useSearchParams } from 'react-router'
import { PAGE_SIZE, usePageNumber } from '../services/paging'

// Previous and Next links, which keep the rest of the address.
export default function Pagination({ total }) {
  const [searchParams] = useSearchParams()
  const page = usePageNumber()
  const pages = Math.ceil(total / PAGE_SIZE)

  if (pages <= 1 && page === 1) return null

  function to(number) {
    const params = new URLSearchParams(searchParams)
    if (number === 1) params.delete('page')
    else params.set('page', number)
    return { search: params.toString() }
  }

  return (
    <nav className="pagination" aria-label="Pages">
      {/* From past the last page, Previous goes back to the last one. */}
      {page > 1 ? <Link to={to(Math.max(1, Math.min(page - 1, pages)))}>Previous</Link> : <span />}
      <span>
        Page {page} of {Math.max(pages, 1)}
      </span>
      {page < pages ? <Link to={to(page + 1)}>Next</Link> : <span />}
    </nav>
  )
}
