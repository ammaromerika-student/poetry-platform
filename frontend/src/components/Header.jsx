import { Link } from 'react-router'
import { useAuthStore } from '../stores/authStore'

export default function Header() {
  const { token, user, status, restore, logOut } = useAuthStore()

  return (
    <header className="header">
      <Link to="/" className="brand">
        Poetry Platform
      </Link>

      <nav aria-label="Account">
        {user && (
          <>
            <Link to="/account" className="username">
              {user.username}
            </Link>
            <button type="button" onClick={logOut}>
              Log out
            </button>
          </>
        )}
        {!user && token && status !== 'error' && <span>Signing in…</span>}
        {!user && token && status === 'error' && (
          <>
            <span className="status-error">Could not sign you in.</span>
            <button type="button" onClick={restore}>
              Try again
            </button>
            <button type="button" onClick={logOut}>
              Log out
            </button>
          </>
        )}
        {!user && !token && (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </nav>
    </header>
  )
}
