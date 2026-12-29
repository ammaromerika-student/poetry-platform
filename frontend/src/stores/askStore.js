import { create } from 'zustand'
import { askPoems } from '../services/api'

// The last question and its answer. Kept here so that opening a source poem and
// coming back does not lose an answer that took a while to write.
export const useAskStore = create((set, get) => ({
  question: '',
  result: null,
  error: null,
  busy: false,

  setQuestion: (question) => set({ question }),

  ask: async () => {
    const question = get().question.trim()
    if (!question || get().busy) return
    set({ busy: true, result: null, error: null })
    try {
      set({ result: await askPoems(question), busy: false })
    } catch (error) {
      set({ error: error.message, busy: false })
    }
  },
}))
