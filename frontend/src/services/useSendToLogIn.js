import { useLocation, useNavigate } from 'react-router'

// For actions that need an account: log in, then come back to this address.
export function useSendToLogIn() {
  const navigate = useNavigate()
  const { pathname, search } = useLocation()
  return () => navigate('/login', { state: { from: pathname + search } })
}
