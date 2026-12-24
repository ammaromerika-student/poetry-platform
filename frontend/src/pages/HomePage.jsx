import { Empty } from '../components/States'

export default function HomePage() {
  return (
    <main className="page">
      <h1>Poetry Platform</h1>
      <p>A place to publish, discover and collect poems.</p>
      <Empty>Poems will appear here soon.</Empty>
    </main>
  )
}
