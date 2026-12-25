import { Link } from 'react-router'
import ReactionButtons from './ReactionButtons'

// A poem in a list, or on its own page where the title is the page's heading.
export default function PoemCard({ poem, single = false }) {
  const Title = single ? 'h1' : 'h2'

  return (
    <article className={single ? 'poem poem-single' : 'poem'}>
      <Title>{single ? poem.title : <Link to={`/poems/${poem.id}`}>{poem.title}</Link>}</Title>
      <p className="poem-author">
        by <Link to={`/users/${poem.author.username}`}>{poem.author.username}</Link>
      </p>
      {/* Plain text, never HTML. The styles keep its line breaks. */}
      <p className="poem-body">{poem.body}</p>
      <ReactionButtons poem={poem} />
    </article>
  )
}
