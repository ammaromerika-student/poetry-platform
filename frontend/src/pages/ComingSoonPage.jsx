import { Empty } from '../components/States'

// Stands in for a page that a later step of this phase builds.
export default function ComingSoonPage({ title }) {
  return (
    <main className="page">
      <h1>{title}</h1>
      <Empty>This page is not ready yet.</Empty>
    </main>
  )
}
