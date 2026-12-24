// Every call to the backend goes through this file.

const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export class ApiError extends Error {
  constructor(message, status, data) {
    super(message)
    this.name = 'ApiError'
    this.status = status // 0 when the API could not be reached
    this.data = data
  }
}

// A validation error (422) lists the fields that were rejected.
function errorMessage(detail) {
  if (typeof detail === 'string') return detail
  const field = detail?.[0]?.loc?.at(-1)
  return field ? `Please check the ${field}.` : 'Something went wrong.'
}

async function request(path, { method = 'GET', body, token } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  let response
  try {
    response = await fetch(`${API_URL}/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError('Could not reach the server.', 0, null)
  }

  // Successful deletes (204) and some server errors have no JSON body.
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(errorMessage(data?.detail), response.status, data)
  }
  return data
}

export const getHealth = () => request('/health')

export const register = (username, email, password) =>
  request('/auth/register', { method: 'POST', body: { username, email, password } })

export const logIn = (email, password) =>
  request('/auth/login', { method: 'POST', body: { email, password } })

export const getMe = (token) => request('/auth/me', { token })
