import { create } from 'zustand'
import { getHealth } from '../services/api'

export const useHealthStore = create((set) => ({
  status: 'loading', // 'loading' | 'ok' | 'error'
  error: null,

  checkHealth: async () => {
    set({ status: 'loading', error: null })
    try {
      await getHealth()
      set({ status: 'ok' })
    } catch (error) {
      const databaseDown = error.data?.database === 'unavailable'
      set({
        status: 'error',
        error: databaseDown ? 'The server is running, but its database is not.' : error.message,
      })
    }
  },
}))
