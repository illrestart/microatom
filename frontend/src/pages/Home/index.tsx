import { useAuthStore } from '@/store/authStore'
import { authService } from '@/services/authService'
import { useNavigate } from 'react-router-dom'

export default function Home() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await authService.logout()
    } catch {
      // Ignore error
    } finally {
      logout()
      navigate('/login')
    }
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">MicroAtom</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">
              Welcome, {user?.username || user?.email}
            </span>
            <button
              onClick={handleLogout}
              className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-md transition-colors"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main>
        <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
          <div className="px-4 py-6 sm:px-0">
            <div className="border-4 border-dashed border-gray-200 rounded-lg p-8">
              <div className="text-center">
                {user?.avatar_url && (
                  <img
                    src={user.avatar_url}
                    alt="Avatar"
                    className="w-24 h-24 rounded-full mx-auto mb-4"
                  />
                )}
                <h2 className="text-2xl font-semibold text-gray-800 mb-2">
                  Welcome to MicroAtom
                </h2>
                <p className="text-gray-600 mb-4">
                  You are logged in as {user?.email}
                </p>
                <div className="bg-gray-50 rounded-lg p-4 max-w-md mx-auto">
                  <h3 className="text-lg font-medium text-gray-700 mb-2">
                    User Information
                  </h3>
                  <ul className="text-left text-sm text-gray-600 space-y-1">
                    <li><strong>ID:</strong> {user?.id}</li>
                    <li><strong>UUID:</strong> {user?.uuid}</li>
                    <li><strong>Email:</strong> {user?.email}</li>
                    <li><strong>Username:</strong> {user?.username || 'N/A'}</li>
                    <li><strong>Status:</strong> {user?.status}</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
