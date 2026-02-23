package com.microatom.app.data.model

data class User(
    val id: Long,
    val uuid: String,
    val email: String,
    val username: String?,
    val avatarUrl: String?,
    val status: String,
    val createdAt: String
)

data class TokenResponse(
    val accessToken: String,
    val refreshToken: String,
    val tokenType: String = "bearer"
)

data class ApiResponse<T>(
    val success: Boolean,
    val code: Int,
    val message: String,
    val data: T?,
    val timestamp: Long
)
