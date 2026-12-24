import { useEffect } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router'
import Header from './components/Header'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import { useAuthStore } from './stores/authStore'

export default function App() {
  const restore = useAuthStore((state) => state.restore)

  useEffect(() => {
    restore()
  }, [restore])

  return (
    <BrowserRouter>
      <Header />
      <Routes>
        <Route path="/" element={<HomePage />} />
        {/* The keys reset the form's state when moving between the two pages. */}
        <Route path="/login" element={<LoginPage key="login" />} />
        <Route path="/register" element={<RegisterPage key="register" />} />
      </Routes>
    </BrowserRouter>
  )
}
