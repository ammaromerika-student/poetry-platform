import PagedList from './PagedList'
import PoemCard from './PoemCard'

export default function PoemList({ load, empty }) {
  return (
    <PagedList
      load={load}
      empty={empty}
      renderItem={(poem) => <PoemCard key={poem.id} poem={poem} />}
    />
  )
}
