import Foundation

@MainActor
class AuthManager: ObservableObject {
    static let shared = AuthManager()

    @Published var currentUser: User?
    @Published var isAuthenticated: Bool = false
    @Published var isLoading: Bool = false
    @Published var errorMessage: String?

    private init() {
        checkAuthentication()
    }

    func checkAuthentication() {
        if let _ = KeychainManager.shared.getString(Constants.StorageKeys.accessToken) {
            isAuthenticated = true
            Task {
                await loadUser()
            }
        }
    }

    func loadUser() async {
        isLoading = true
        errorMessage = nil

        do {
            let user = try await AuthService.shared.getCurrentUser()
            currentUser = user
            saveUser(user)
        } catch {
            errorMessage = error.localizedDescription
        }

        isLoading = false
    }

    func loginWithGoogle(idToken: String) async {
        isLoading = true
        errorMessage = nil

        do {
            let tokens = try await AuthService.shared.loginWithGoogle(idToken: idToken)
            saveTokens(tokens)
            let user = try await AuthService.shared.getCurrentUser()
            currentUser = user
            saveUser(user)
            isAuthenticated = true
        } catch {
            errorMessage = error.localizedDescription
        }

        isLoading = false
    }

    func loginWithFacebook(accessToken: String) async {
        isLoading = true
        errorMessage = nil

        do {
            let tokens = try await AuthService.shared.loginWithFacebook(accessToken: accessToken)
            saveTokens(tokens)
            let user = try await AuthService.shared.getCurrentUser()
            currentUser = user
            saveUser(user)
            isAuthenticated = true
        } catch {
            errorMessage = error.localizedDescription
        }

        isLoading = false
    }

    func logout() {
        KeychainManager.shared.clear()
        UserDefaults.standard.removeObject(forKey: Constants.StorageKeys.user)
        currentUser = nil
        isAuthenticated = false
    }

    private func saveTokens(_ tokens: TokenResponse) {
        _ = KeychainManager.shared.save(tokens.accessToken, for: Constants.StorageKeys.accessToken)
        _ = KeychainManager.shared.save(tokens.refreshToken, for: Constants.StorageKeys.refreshToken)
    }

    private func saveUser(_ user: User) {
        if let data = try? JSONEncoder().encode(user) {
            UserDefaults.standard.set(data, forKey: Constants.StorageKeys.user)
        }
    }

    func getSavedUser() -> User? {
        guard let data = UserDefaults.standard.data(forKey: Constants.StorageKeys.user) else {
            return nil
        }
        return try? JSONDecoder().decode(User.self, from: data)
    }
}
