import { useNavigate } from 'react-router'
import CollectionForm from '../components/CollectionForm'
import { createCollection } from '../services/api'

export default function NewCollectionPage() {
  const navigate = useNavigate()

  async function save(fields, token) {
    const collection = await createCollection(fields, token)
    navigate(`/collections/${collection.id}`, { replace: true })
  }

  return (
    <main className="page">
      <h1>New collection</h1>
      <CollectionForm submitLabel="Create" cancelTo="/collections" onSave={save} />
    </main>
  )
}
