import { useApi } from '../services/useApi'
import Pagination from './Pagination'
import PoemCard from './PoemCard'
import { Empty, ErrorMessage, Loading } from './States'

// A page of poems with its loading, error and empty states. `load` is as for
// useApi, and `empty` says what to do when there are no poems at all.
export default function PoemList({ load, empty }) {
  const { data, error, loading, reload } = useApi(load)

  if (loading) return <Loading />
  if (error) return <ErrorMessage message={error.message} onRetry={reload} />

  return (
    <>
      {data.items.map((poem) => (
        <PoemCard key={poem.id} poem={poem} />
      ))}
      {data.items.length === 0 && (
        <Empty>{data.total > 0 ? 'There are no poems on this page.' : empty}</Empty>
      )}
      <Pagination total={data.total} />
    </>
  )
}
