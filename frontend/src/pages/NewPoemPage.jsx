import { useNavigate } from 'react-router'
import PoemForm from '../components/PoemForm'
import { createPoem } from '../services/api'

export default function NewPoemPage() {
  const navigate = useNavigate()

  async function save(fields, token) {
    const poem = await createPoem(fields, token)
    navigate(`/poems/${poem.id}`, { replace: true })
  }

  return (
    <main className="page">
      <h1>Write a poem</h1>
      <PoemForm submitLabel="Publish" cancelTo="/" onSave={save} />
    </main>
  )
}
