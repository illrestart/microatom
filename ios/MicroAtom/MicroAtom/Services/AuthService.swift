import Foundation

class AuthService {
    static let shared = AuthService()

    private init() {}

    func getCurrentUser() async throws -> User {
        let response: ApiResponse<User> = try await APIClient.shared.request(
            endpoint: "/auth/me",
            authenticated: true
        )
        guard let user = response.data else {
            throw NetworkError.noData
        }
        return user
    }

    func loginWithGoogle(idToken: String) async throws -> TokenResponse {
        let response: ApiResponse<TokenResponse> = try await APIClient.shared.request(
            endpoint: "/auth/oauth/google/token",
            method: "POST",
            body: ["id_token": idToken, "provider": "google"]
        )
        guard let tokens = response.data else {
            throw NetworkError.noData
        }
        return tokens
    }

    func loginWithFacebook(accessToken: String) async throws -> TokenResponse {
        let response: ApiResponse<TokenResponse> = try await APIClient.shared.request(
            endpoint: "/auth/oauth/facebook/token",
            method: "POST",
            body: ["access_token": accessToken, "provider": "facebook"]
        )
        guard let tokens = response.data else {
            throw NetworkError.noData
        }
        return tokens
    }

    func refreshToken() async throws -> TokenResponse {
        guard let refreshToken = KeychainManager.shared.getString(Constants.StorageKeys.refreshToken) else {
            throw NetworkError.unauthorized
        }

        let response: ApiResponse<TokenResponse> = try await APIClient.shared.request(
            endpoint: "/auth/token/refresh",
            method: "POST",
            body: ["refresh_token": refreshToken]
        )
        guard let tokens = response.data else {
            throw NetworkError.noData
        }
        return tokens
    }
}
