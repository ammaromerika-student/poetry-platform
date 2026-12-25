import { useSaveForm } from '../services/useSaveForm'
import FormEnd from './FormEnd'

// The form for creating and for editing a collection. The limits match the API's.
// `onSave` gets { name, description } and the token.
export default function CollectionForm({ collection, submitLabel, cancelTo, onSave }) {
  const { fields, handleChange, handleSubmit, busy, error } = useSaveForm(
    { name: collection?.name ?? '', description: collection?.description ?? '' },
    onSave,
  )

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Name
        <input
          name="name"
          value={fields.name}
          onChange={handleChange}
          maxLength={100}
          required
        />
      </label>
      <label>
        Description (optional)
        <textarea
          name="description"
          value={fields.description}
          onChange={handleChange}
          rows={4}
          maxLength={500}
        />
        <small>{fields.description.length} of 500 characters</small>
      </label>
      <FormEnd busy={busy} error={error} submitLabel={submitLabel} cancelTo={cancelTo} />
    </form>
  )
}
