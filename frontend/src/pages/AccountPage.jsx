import { useAuthStore } from '../stores/authStore'

// Only shown inside ProtectedRoute, so there is always a user.
export default function AccountPage() {
  const user = useAuthStore((state) => state.user)

  return (
    <main className="page">
      <h1>Your account</h1>
      <dl className="details">
        <dt>Username</dt>
        <dd>{user.username}</dd>
        <dt>Email</dt>
        <dd>{user.email}</dd>
      </dl>
    </main>
  )
}
