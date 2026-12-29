import { useEffect } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router'
import Header from './components/Header'
import ProtectedRoute from './components/ProtectedRoute'
import AccountPage from './pages/AccountPage'
import AskPage from './pages/AskPage'
import CollectionPage from './pages/CollectionPage'
import CollectionsPage from './pages/CollectionsPage'
import EditCollectionPage from './pages/EditCollectionPage'
import EditPoemPage from './pages/EditPoemPage'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import NewCollectionPage from './pages/NewCollectionPage'
import NewPoemPage from './pages/NewPoemPage'
import NotFoundPage from './pages/NotFoundPage'
import PoemPage from './pages/PoemPage'
import ProfilePage from './pages/ProfilePage'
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
        <Route path="/poems/:id" element={<PoemPage />} />
        <Route path="/users/:username" element={<ProfilePage />} />
        <Route path="/collections" element={<CollectionsPage />} />
        <Route path="/ask" element={<AskPage />} />
        <Route path="/collections/:id" element={<CollectionPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="/account" element={<AccountPage />} />
          <Route path="/poems/new" element={<NewPoemPage />} />
          <Route path="/poems/:id/edit" element={<EditPoemPage />} />
          <Route path="/collections/new" element={<NewCollectionPage />} />
          <Route path="/collections/:id/edit" element={<EditCollectionPage />} />
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  )
}
