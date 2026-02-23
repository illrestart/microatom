import axios from 'axios'
import { API_BASE_URL, STORAGE_KEYS } from '@/config/constants'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN)
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN)
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/admin/auth/token/refresh`, {
            refresh_token: refreshToken,
          })

          const { access_token, refresh_token } = response.data.data
          localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, access_token)
          localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, refresh_token)

          originalRequest.headers.Authorization = `Bearer ${access_token}`
          return api(originalRequest)
        } catch {
          localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN)
          localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN)
          localStorage.removeItem(STORAGE_KEYS.ADMIN)
          window.location.href = '/login'
        }
      }
    }

    return Promise.reject(error)
  }
)

export default api
