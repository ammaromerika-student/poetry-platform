import { Link } from 'react-router'

export default function CollectionNotFound() {
  return (
    <>
      <h1>Collection not found</h1>
      <p>
        It may have been deleted. <Link to="/collections">See all collections</Link>.
      </p>
    </>
  )
}
