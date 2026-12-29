import { Link, NavLink } from 'react-router'
import { useAuthStore } from '../stores/authStore'

export default function Header() {
  const { token, user, status, restore, logOut } = useAuthStore()

  return (
    <header className="header">
      <Link to="/" className="brand">
        Poetry Platform
      </Link>

      <nav aria-label="Main">
        <NavLink to="/" end>
          Home
        </NavLink>
        <NavLink to="/collections">Collections</NavLink>
        <NavLink to="/ask">Ask</NavLink>
        {user && (
          <>
            <NavLink to="/poems/new">Write</NavLink>
            <NavLink to={`/users/${user.username}`} className="username">
              {user.username}
            </NavLink>
            <NavLink to="/account">Account</NavLink>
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
            <NavLink to="/login">Log in</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </nav>
    </header>
  )
}
