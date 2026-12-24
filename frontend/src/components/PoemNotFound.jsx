import { Link } from 'react-router'

export default function PoemNotFound() {
  return (
    <>
      <h1>Poem not found</h1>
      <p>
        It may have been deleted. <Link to="/">See all poems</Link>.
      </p>
    </>
  )
}
