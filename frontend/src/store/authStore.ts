import { create } from 'zustand'
import { STORAGE_KEYS } from '@/config/constants'
import type { User, AuthState } from '@/types/auth'

interface AuthActions {
  setAuth: (accessToken: string, refreshToken: string, user: User) => void
  logout: () => void
  updateUser: (user: User) => void
}

const getInitialState = (): AuthState => {
  const accessToken = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN)
  const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN)
  const userStr = localStorage.getItem(STORAGE_KEYS.USER)
  const user = userStr ? JSON.parse(userStr) : null

  return {
    user,
    accessToken,
    refreshToken,
    isAuthenticated: !!accessToken,
  }
}

export const useAuthStore = create<AuthState & AuthActions>((set) => ({
  ...getInitialState(),

  setAuth: (accessToken: string, refreshToken: string, user: User) => {
    localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, accessToken)
    localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, refreshToken)
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user))

    set({
      accessToken,
      refreshToken,
      user,
      isAuthenticated: true,
    })
  },

  logout: () => {
    localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN)
    localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN)
    localStorage.removeItem(STORAGE_KEYS.USER)

    set({
      accessToken: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,
    })
  },

  updateUser: (user: User) => {
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user))
    set({ user })
  },
}))
