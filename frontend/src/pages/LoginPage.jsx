import AuthForm from '../components/AuthForm'
import { useAuthStore } from '../stores/authStore'

export default function LoginPage() {
  const logIn = useAuthStore((state) => state.logIn)

  return (
    <AuthForm
      title="Log in"
      submitLabel="Log in"
      busyLabel="Logging in…"
      onSubmit={({ email, password }) => logIn(email, password)}
    >
      <label>
        Email
        <input name="email" type="email" autoComplete="email" maxLength={254} required />
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autoComplete="current-password"
          maxLength={128}
          required
        />
      </label>
    </AuthForm>
  )
}
