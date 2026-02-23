package com.microatom.app.data.remote.api

import com.microatom.app.data.model.ApiResponse
import com.microatom.app.data.model.TokenResponse
import com.microatom.app.data.model.User
import com.microatom.app.data.remote.dto.OAuthRequest
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST

interface AuthApi {

    @POST("auth/oauth/google/token")
    suspend fun loginWithGoogle(
        @Body request: OAuthRequest
    ): ApiResponse<TokenResponse>

    @POST("auth/oauth/facebook/token")
    suspend fun loginWithFacebook(
        @Body request: OAuthRequest
    ): ApiResponse<TokenResponse>

    @GET("auth/me")
    suspend fun getCurrentUser(
        @Header("Authorization") token: String
    ): ApiResponse<User>

    @POST("auth/token/refresh")
    suspend fun refreshToken(
        @Body refreshToken: Map<String, String>
    ): ApiResponse<TokenResponse>
}
