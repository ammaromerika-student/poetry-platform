import { create } from 'zustand'
import { getMe, logIn, register } from '../services/api'

// Kept here so that a refresh does not sign the user out.
const TOKEN_KEY = 'poetry.token'

export const useAuthStore = create((set, get) => ({
  token: localStorage.getItem(TOKEN_KEY),
  user: null,
  status: 'idle', // while restoring a saved log in: 'idle' | 'loading' | 'error'

  // Loads the user for a saved token. A token the API rejects is forgotten.
  restore: async () => {
    const { token } = get()
    if (!token) return
    set({ status: 'loading' })
    try {
      const user = await getMe(token)
      // Ignore the answer if the user logged in or out while waiting.
      if (get().token === token) set({ user, status: 'idle' })
    } catch (error) {
      if (get().token !== token) return
      if (error.status === 401) get().logOut()
      else set({ status: 'error' }) // keep the token and allow another try
    }
  },

  logIn: async (email, password) => {
    const { access_token: token } = await logIn(email, password)
    const user = await getMe(token)
    localStorage.setItem(TOKEN_KEY, token)
    set({ token, user, status: 'idle' })
  },

  register: async (username, email, password) => {
    await register(username, email, password)
    await get().logIn(email, password)
  },

  logOut: () => {
    localStorage.removeItem(TOKEN_KEY)
    set({ token: null, user: null, status: 'idle' })
  },
}))
