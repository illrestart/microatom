import api from './api'
import { API_BASE_URL, OAUTH_PROVIDERS } from '@/config/constants'
import type { User, TokenResponse } from '@/types/auth'
import type { ApiResponse } from '@/types/api'

export const authService = {
  initiateOAuth: (provider: keyof typeof OAUTH_PROVIDERS) => {
    const providerValue = OAUTH_PROVIDERS[provider].toLowerCase()
    window.location.href = `${API_BASE_URL}/auth/oauth/${providerValue}`
  },

  refreshToken: async (refreshToken: string): Promise<TokenResponse> => {
    const response = await api.post<ApiResponse<TokenResponse>>('/auth/token/refresh', {
      refresh_token: refreshToken,
    })
    return response.data.data
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout')
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<ApiResponse<User>>('/auth/me')
    return response.data.data
  },
}
