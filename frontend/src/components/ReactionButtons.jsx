import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router'
import { clearReaction, setReaction } from '../services/api'
import { useAuthStore } from '../stores/authStore'

// Like and Dislike, with their counts. Pressing the chosen one again clears it.
export default function ReactionButtons({ poem }) {
  const { token, logOut } = useAuthStore()
  const navigate = useNavigate()
  const { pathname, search } = useLocation()
  // Starts from the loaded poem, then follows what the reader presses.
  const [state, setState] = useState(poem)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  function sendToLogIn() {
    navigate('/login', { state: { from: pathname + search } })
  }

  async function react(reaction) {
    if (!token) return sendToLogIn()
    setBusy(true)
    setError(null)
    try {
      if (state.my_reaction === reaction) {
        await clearReaction(poem.id, token)
        // Clearing returns no poem, so take the reaction off the count here.
        const count = `${reaction}_count`
        setState({ ...state, my_reaction: null, [count]: state[count] - 1 })
      } else {
        setState(await setReaction(poem.id, reaction, token))
      }
    } catch (reactError) {
      if (reactError.status === 401) {
        logOut()
        return sendToLogIn()
      }
      setError(reactError.message)
    }
    setBusy(false)
  }

  const button = (reaction, label) => (
    <button
      type="button"
      className="reaction"
      aria-pressed={state.my_reaction === reaction}
      onClick={() => react(reaction)}
      disabled={busy}
    >
      {label} · {state[`${reaction}_count`]}
    </button>
  )

  return (
    <>
      <div className="actions">
        {button('like', 'Like')}
        {button('dislike', 'Dislike')}
      </div>
      {error && (
        <p className="status-error" role="alert">
          {error}
        </p>
      )}
    </>
  )
}
