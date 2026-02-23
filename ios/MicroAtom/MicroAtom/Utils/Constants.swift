import Foundation

enum Constants {
    static let apiBaseURL = "http://localhost:8000/api/v1"

    enum StorageKeys {
        static let accessToken = "access_token"
        static let refreshToken = "refresh_token"
        static let user = "user"
    }

    enum OAuth {
        static let googleClientID = "YOUR_GOOGLE_CLIENT_ID"
        static let facebookAppID = "YOUR_FACEBOOK_APP_ID"
    }
}
