import Foundation

struct User: Codable, Identifiable {
    let id: Int
    let uuid: String
    let email: String
    let username: String?
    let avatarUrl: String?
    let status: String
    let createdAt: String

    enum CodingKeys: String, CodingKey {
        case id, uuid, email, username, status
        case avatarUrl = "avatar_url"
        case createdAt = "created_at"
    }
}

struct TokenResponse: Codable {
    let accessToken: String
    let refreshToken: String
    let tokenType: String

    enum CodingKeys: String, CodingKey {
        case accessToken = "access_token"
        case refreshToken = "refresh_token"
        case tokenType = "token_type"
    }
}

struct ApiResponse<T: Codable>: Codable {
    let success: Bool
    let code: Int
    let message: String
    let data: T?
    let timestamp: Int
}
