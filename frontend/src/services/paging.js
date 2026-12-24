import { useSearchParams } from 'react-router'

export const PAGE_SIZE = 20

// The page number in the address, such as ?page=2. Anything else is page 1.
export function usePageNumber() {
  const [searchParams] = useSearchParams()
  const page = Number(searchParams.get('page'))
  // The upper limit keeps the offset within what the API accepts.
  return Number.isInteger(page) && page > 0 && page <= 1_000_000 ? page : 1
}
