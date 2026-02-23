export interface ApiResponse<T = unknown> {
  success: boolean
  code: number
  message: string
  data: T
  timestamp: number
}

export interface ApiError {
  success: false
  code: number
  message: string
  error?: {
    type: string
    details: string
  }
  timestamp: number
}
