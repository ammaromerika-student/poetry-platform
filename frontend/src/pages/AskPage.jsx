import { Link } from 'react-router'
import { Empty, ErrorMessage } from '../components/States'
import { useAskStore } from '../stores/askStore'

export default function AskPage() {
  const { question, result, error, busy, setQuestion, ask } = useAskStore()

  function handleSubmit(event) {
    event.preventDefault()
    ask()
  }

  return (
    <main className="page">
      <h1>Ask about the poems</h1>
      <p>Ask in English. The answer is written from the poems here.</p>

      <form className="form" onSubmit={handleSubmit}>
        <label>
          Your question
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            maxLength={300}
            required
          />
        </label>
        <div className="actions">
          <button type="submit" disabled={busy || !question.trim()}>
            {busy ? 'Asking…' : 'Ask'}
          </button>
        </div>
      </form>

      <div className="answer">
        {busy && (
          <section className="status" aria-live="polite">
            <p>Reading the poems… This can take a minute or more.</p>
          </section>
        )}
        {error && <ErrorMessage message={error} onRetry={ask} />}
        {!busy && !error && !result && (
          <Empty>Try “Which poem is about the sea?”</Empty>
        )}
        {result && (
          <section aria-live="polite">
            <h2>Answer</h2>
            <p className="answer-text">{result.answer}</p>
            {result.sources.length > 0 && (
              <>
                <h2>Poems used</h2>
                <ul className="sources">
                  {result.sources.map((source) => (
                    <li key={source.id}>
                      <Link to={`/poems/${source.id}`}>{source.title}</Link> by{' '}
                      {source.author.username}
                    </li>
                  ))}
                </ul>
              </>
            )}
          </section>
        )}
      </div>
    </main>
  )
}
