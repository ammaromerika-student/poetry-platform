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

// Adds the values that are set to the address, such as ?limit=20&q=sea.
function withQuery(path, params) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, value]) => value !== undefined && value !== ''),
  ).toString()
  return query ? `${path}?${query}` : path
}

const poemPath = (id) => `/poems/${encodeURIComponent(id)}`
const userPath = (username) => `/users/${encodeURIComponent(username)}`
const collectionPath = (id) => `/collections/${encodeURIComponent(id)}`
const collectionPoemPath = (id, poemId) =>
  `${collectionPath(id)}/poems/${encodeURIComponent(poemId)}`

// Accounts

export const register = (username, email, password) =>
  request('/auth/register', { method: 'POST', body: { username, email, password } })

export const logIn = (email, password) =>
  request('/auth/login', { method: 'POST', body: { email, password } })

export const getMe = (token) => request('/auth/me', { token })

// Poems. A token is optional when reading; it adds the reader's own reaction.

export const getPoems = ({ limit, offset, author, q }, token) =>
  request(withQuery('/poems', { limit, offset, author, q }), { token })

export const getPoem = (id, token) => request(poemPath(id), { token })

export const createPoem = (poem, token) =>
  request('/poems', { method: 'POST', body: poem, token })

export const updatePoem = (id, changes, token) =>
  request(poemPath(id), { method: 'PATCH', body: changes, token })

export const deletePoem = (id, token) => request(poemPath(id), { method: 'DELETE', token })

export const setReaction = (id, reaction, token) =>
  request(`${poemPath(id)}/reaction`, { method: 'PUT', body: { reaction }, token })

export const clearReaction = (id, token) =>
  request(`${poemPath(id)}/reaction`, { method: 'DELETE', token })

// Profiles, follows and the feed

export const getUser = (username, token) => request(userPath(username), { token })

export const followUser = (username, token) =>
  request(`${userPath(username)}/follow`, { method: 'PUT', token })

export const unfollowUser = (username, token) =>
  request(`${userPath(username)}/follow`, { method: 'DELETE', token })

export const getFeed = ({ limit, offset }, token) =>
  request(withQuery('/feed', { limit, offset }), { token })

// Asking about the poems. Public, and slow: a model writes the answer.

export const askPoems = (question) => request('/ask', { method: 'POST', body: { question } })

// Collections

export const getCollections = ({ limit, offset, owner }) =>
  request(withQuery('/collections', { limit, offset, owner }))

export const getCollection = (id) => request(collectionPath(id))

export const getCollectionPoems = (id, { limit, offset }, token) =>
  request(withQuery(`${collectionPath(id)}/poems`, { limit, offset }), { token })

export const createCollection = (collection, token) =>
  request('/collections', { method: 'POST', body: collection, token })

export const updateCollection = (id, changes, token) =>
  request(collectionPath(id), { method: 'PATCH', body: changes, token })

export const deleteCollection = (id, token) =>
  request(collectionPath(id), { method: 'DELETE', token })

export const addPoemToCollection = (id, poemId, token) =>
  request(collectionPoemPath(id, poemId), { method: 'PUT', token })

export const removePoemFromCollection = (id, poemId, token) =>
  request(collectionPoemPath(id, poemId), { method: 'DELETE', token })
