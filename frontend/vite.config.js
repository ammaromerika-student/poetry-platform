import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  // The API's CORS settings allow this exact port, so fail instead of picking another.
  server: { port: 5173, strictPort: true },
})
