package com.microatom.app.data.remote.dto

import com.google.gson.annotations.SerializedName

data class OAuthRequest(
    @SerializedName("id_token")
    val idToken: String? = null,

    @SerializedName("access_token")
    val accessToken: String? = null,

    val provider: String
)
