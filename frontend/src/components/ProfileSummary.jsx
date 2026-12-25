import { useState } from 'react'
import { followUser, unfollowUser } from '../services/api'
import { useSendToLogIn } from '../services/useSendToLogIn'
import { useAuthStore } from '../stores/authStore'

const count = (number, word) => `${number} ${word}${number === 1 ? '' : 's'}`

// A user's name and counts, with a follow button on other people's profiles.
export default function ProfileSummary({ profile }) {
  const { token, user, logOut } = useAuthStore()
  const sendToLogIn = useSendToLogIn()
  // Starts from the loaded profile, then follows what the reader presses.
  const [state, setState] = useState(profile)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  // While a saved log in is being checked, it is not yet known whose this is.
  const canFollow = !token || (user && user.username !== profile.username)

  async function toggleFollow() {
    if (!token) return sendToLogIn()
    setBusy(true)
    setError(null)
    try {
      if (state.is_following) {
        await unfollowUser(profile.username, token)
        // Unfollowing returns no profile, so take the follower off here.
        setState({ ...state, is_following: false, follower_count: state.follower_count - 1 })
      } else {
        setState(await followUser(profile.username, token))
      }
    } catch (followError) {
      if (followError.status === 401) {
        logOut()
        return sendToLogIn()
      }
      setError(followError.message)
    }
    setBusy(false)
  }

  const joined = new Date(profile.created_at).toLocaleDateString('en-GB', {
    month: 'long',
    year: 'numeric',
  })

  return (
    <header className="profile">
      <h1>{profile.username}</h1>
      <p>Joined {joined}</p>
      <p>
        {count(state.poem_count, 'poem')} · {count(state.follower_count, 'follower')} ·{' '}
        {state.following_count} following
      </p>
      {canFollow && (
        <button type="button" onClick={toggleFollow} disabled={busy}>
          {state.is_following ? 'Unfollow' : 'Follow'}
        </button>
      )}
      {error && (
        <p className="status-error" role="alert">
          {error}
        </p>
      )}
    </header>
  )
}
