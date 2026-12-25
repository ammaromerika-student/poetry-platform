import { Navigate, Outlet, useLocation } from 'react-router'
import { ErrorMessage, Loading } from './States'
import { useAuthStore } from '../stores/authStore'

// Wrap routes that need a log in with this. The API still checks every request.
export default function ProtectedRoute() {
  const { token, user, status, restore } = useAuthStore()
  const location = useLocation()

  if (user) return <Outlet />

  // Signed out: remember the page, to return to it after logging in.
  if (!token) return <Navigate to="/login" replace state={{ from: location.pathname }} />

  // A saved log in that is still being checked.
  return (
    <main className="page">
      {status === 'error' ? (
        <ErrorMessage message="Could not load your account." onRetry={restore} />
      ) : (
        <Loading />
      )}
    </main>
  )
}
