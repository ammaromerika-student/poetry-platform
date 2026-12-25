import { useSaveForm } from '../services/useSaveForm'
import FormEnd from './FormEnd'

// The form for writing and for editing a poem. The limits match the API's.
// `onSave` gets { title, body } and the token.
export default function PoemForm({ poem, submitLabel, cancelTo, onSave }) {
  const { fields, handleChange, handleSubmit, busy, error } = useSaveForm(
    { title: poem?.title ?? '', body: poem?.body ?? '' },
    onSave,
  )

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Title
        <input
          name="title"
          value={fields.title}
          onChange={handleChange}
          maxLength={200}
          required
        />
      </label>
      <label>
        Poem
        <textarea
          name="body"
          value={fields.body}
          onChange={handleChange}
          rows={12}
          maxLength={1000}
          required
        />
        <small>{fields.body.length} of 1000 characters</small>
      </label>
      <FormEnd busy={busy} error={error} submitLabel={submitLabel} cancelTo={cancelTo} />
    </form>
  )
}
