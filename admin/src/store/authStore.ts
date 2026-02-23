import { create } from 'zustand'
import { STORAGE_KEYS } from '@/config/constants'
import type { Admin, AuthState } from '@/types/admin'

interface AuthActions {
  setAuth: (accessToken: string, refreshToken: string, admin: Admin) => void
  logout: () => void
  updateAdmin: (admin: Admin) => void
}

const getInitialState = (): AuthState => {
  const accessToken = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN)
  const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN)
  const adminStr = localStorage.getItem(STORAGE_KEYS.ADMIN)
  const admin = adminStr ? JSON.parse(adminStr) : null

  return {
    admin,
    accessToken,
    refreshToken,
    isAuthenticated: !!accessToken,
  }
}

export const useAuthStore = create<AuthState & AuthActions>((set) => ({
  ...getInitialState(),

  setAuth: (accessToken: string, refreshToken: string, admin: Admin) => {
    localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, accessToken)
    localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, refreshToken)
    localStorage.setItem(STORAGE_KEYS.ADMIN, JSON.stringify(admin))

    set({
      accessToken,
      refreshToken,
      admin,
      isAuthenticated: true,
    })
  },

  logout: () => {
    localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN)
    localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN)
    localStorage.removeItem(STORAGE_KEYS.ADMIN)

    set({
      accessToken: null,
      refreshToken: null,
      admin: null,
      isAuthenticated: false,
    })
  },

  updateAdmin: (admin: Admin) => {
    localStorage.setItem(STORAGE_KEYS.ADMIN, JSON.stringify(admin))
    set({ admin })
  },
}))
