package com.microatom.app.data.repository

import com.google.gson.Gson
import com.microatom.app.data.local.preferences.AuthPreferences
import com.microatom.app.data.model.TokenResponse
import com.microatom.app.data.model.User
import com.microatom.app.data.remote.api.AuthApi
import com.microatom.app.data.remote.dto.OAuthRequest
import kotlinx.coroutines.flow.first
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthRepository @Inject constructor(
    private val authApi: AuthApi,
    private val authPreferences: AuthPreferences,
    private val gson: Gson
) {
    suspend fun loginWithGoogle(idToken: String): Result<User> {
        return try {
            val response = authApi.loginWithGoogle(
                OAuthRequest(idToken = idToken, provider = "google")
            )
            if (response.success && response.data != null) {
                saveTokens(response.data)
                val user = getCurrentUser()
                Result.success(user)
            } else {
                Result.failure(Exception(response.message))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun loginWithFacebook(accessToken: String): Result<User> {
        return try {
            val response = authApi.loginWithFacebook(
                OAuthRequest(accessToken = accessToken, provider = "facebook")
            )
            if (response.success && response.data != null) {
                saveTokens(response.data)
                val user = getCurrentUser()
                Result.success(user)
            } else {
                Result.failure(Exception(response.message))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getCurrentUser(): User {
        val token = authPreferences.accessToken.first()
        val response = authApi.getCurrentUser("Bearer $token")
        if (response.success && response.data != null) {
            authPreferences.saveUser(gson.toJson(response.data))
            return response.data
        }
        throw Exception(response.message)
    }

    suspend fun isLoggedIn(): Boolean {
        return authPreferences.accessToken.first() != null
    }

    suspend fun getSavedUser(): User? {
        val json = authPreferences.userJson.first()
        return json?.let { gson.fromJson(it, User::class.java) }
    }

    suspend fun logout() {
        authPreferences.clearAll()
    }

    private suspend fun saveTokens(tokens: TokenResponse) {
        authPreferences.saveTokens(tokens.accessToken, tokens.refreshToken)
    }
}
