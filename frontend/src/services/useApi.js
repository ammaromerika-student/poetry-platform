import { useCallback, useEffect, useMemo, useState } from 'react'
import { useAuthStore } from '../stores/authStore'

// Loads data for a view: const { data, error, loading, reload } = useApi(load)
// `load` gets the token and calls services/api.js. Wrap it in useCallback, as a
// new function means a new load.
export function useApi(load) {
  const token = useAuthStore((state) => state.token)
  const logOut = useAuthStore((state) => state.logOut)
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState({})
  const request = useMemo(() => ({ load, token, attempt }), [load, token, attempt])

  useEffect(() => {
    // Set when a newer request replaces this one, so that a late answer is ignored.
    let replaced = false
    request.load(request.token).then(
      (data) => {
        if (!replaced) setResult({ request, data })
      },
      (error) => {
        if (replaced) return
        // An expired log in: sign out, which loads again as a visitor.
        if (error.status === 401 && request.token) logOut()
        else setResult({ request, error })
      },
    )
    return () => {
      replaced = true
    }
  }, [request, logOut])

  const reload = useCallback(() => setAttempt((previous) => previous + 1), [])
  const loading = result.request !== request

  return {
    data: loading ? null : (result.data ?? null),
    error: loading ? null : (result.error ?? null),
    loading,
    reload,
  }
}
