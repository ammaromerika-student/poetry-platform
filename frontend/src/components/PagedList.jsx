import { useApi } from '../services/useApi'
import Pagination from './Pagination'
import { Empty, ErrorMessage, Loading } from './States'

// A page of a list with its loading, error and empty states. `load` is as for
// useApi, `empty` says what to do when there is nothing at all, and
// `renderItem` gets an item and a function that loads the page again.
export default function PagedList({ load, empty, renderItem }) {
  const { data, error, loading, reload } = useApi(load)

  if (loading) return <Loading />
  if (error) return <ErrorMessage message={error.message} onRetry={reload} />

  return (
    <>
      {data.items.map((item) => renderItem(item, reload))}
      {data.items.length === 0 && (
        <Empty>{data.total > 0 ? 'There is nothing on this page.' : empty}</Empty>
      )}
      <Pagination total={data.total} />
    </>
  )
}
