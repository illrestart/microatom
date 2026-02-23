export interface Admin {
  id: number
  uuid: string
  username: string
  email: string
  role: string
  status: string
  totp_enabled: boolean
  last_login_at: string | null
  created_at: string
}

export interface LoginResponse {
  requires_2fa: boolean
  temp_token?: string
  access_token?: string
  refresh_token?: string
  admin?: Admin
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface TwoFactorSetup {
  secret: string
  qr_code_base64: string
  uri: string
}

export interface AuthState {
  admin: Admin | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
}
