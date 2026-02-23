import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import AdminLayout from '@/components/layout/AdminLayout'
import Login from '@/pages/Login'
import TwoFactorVerify from '@/pages/TwoFactor/Verify'
import Dashboard from '@/pages/Dashboard'
import TwoFactorSetup from '@/pages/TwoFactor/Setup'
import Users from '@/pages/Users'
import Admins from '@/pages/Admins'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />
}

function PublicRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? <Navigate to="/" /> : <>{children}</>
}

export default function AppRoutes() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        }
      />
      <Route path="/2fa/verify" element={<TwoFactorVerify />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <AdminLayout />
          </PrivateRoute>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="users" element={<Users />} />
        <Route path="admins" element={<Admins />} />
        <Route path="2fa/setup" element={<TwoFactorSetup />} />
      </Route>
    </Routes>
  )
}
