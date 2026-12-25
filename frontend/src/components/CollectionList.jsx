import { Link } from 'react-router'
import PagedList from './PagedList'

export default function CollectionList({ load, empty }) {
  return (
    <PagedList
      load={load}
      empty={empty}
      renderItem={(collection) => (
        <article className="poem" key={collection.id}>
          <h2>
            <Link to={`/collections/${collection.id}`}>{collection.name}</Link>
          </h2>
          <p className="poem-author">
            by <Link to={`/users/${collection.owner.username}`}>{collection.owner.username}</Link>
          </p>
          {collection.description && <p className="poem-body">{collection.description}</p>}
          <p className="poem-author">
            {collection.poem_count} {collection.poem_count === 1 ? 'poem' : 'poems'}
          </p>
        </article>
      )}
    />
  )
}
