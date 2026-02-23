import api from './api'
import type { Admin, LoginResponse, TwoFactorSetup } from '@/types/admin'
import type { ApiResponse } from '@/types/api'

export const authService = {
  login: async (username: string, password: string): Promise<LoginResponse> => {
    const response = await api.post<ApiResponse<LoginResponse>>('/admin/auth/login', {
      username,
      password,
    })
    return response.data.data
  },

  verify2FA: async (tempToken: string, totpCode: string): Promise<LoginResponse> => {
    const response = await api.post<ApiResponse<LoginResponse>>('/admin/auth/2fa/verify', {
      temp_token: tempToken,
      totp_code: totpCode,
    })
    return response.data.data
  },

  setup2FA: async (): Promise<TwoFactorSetup> => {
    const response = await api.post<ApiResponse<TwoFactorSetup>>('/admin/auth/2fa/setup')
    return response.data.data
  },

  enable2FA: async (totpCode: string): Promise<void> => {
    await api.post('/admin/auth/2fa/enable', { totp_code: totpCode })
  },

  disable2FA: async (): Promise<void> => {
    await api.post('/admin/auth/2fa/disable')
  },

  getCurrentAdmin: async (): Promise<Admin> => {
    const response = await api.get<ApiResponse<Admin>>('/admin/auth/me')
    return response.data.data
  },

  logout: async (): Promise<void> => {
    // Admin logout is handled client-side by clearing tokens
  },
}
