import AuthForm from '../components/AuthForm'
import { useAuthStore } from '../stores/authStore'

export default function RegisterPage() {
  const register = useAuthStore((state) => state.register)

  return (
    <AuthForm
      title="Register"
      submitLabel="Create account"
      busyLabel="Creating account…"
      onSubmit={({ username, email, password }) => register(username, email, password)}
    >
      <label>
        Username
        <input
          name="username"
          autoComplete="username"
          autoCapitalize="none"
          pattern="[A-Za-z0-9_]{3,30}"
          title="3 to 30 letters, digits or underscores"
          maxLength={30}
          required
        />
        <small>3 to 30 letters, digits or underscores</small>
      </label>
      <label>
        Email
        <input name="email" type="email" autoComplete="email" maxLength={254} required />
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autoComplete="new-password"
          minLength={8}
          maxLength={128}
          required
        />
        <small>At least 8 characters</small>
      </label>
    </AuthForm>
  )
}
