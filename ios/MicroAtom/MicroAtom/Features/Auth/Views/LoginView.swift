import SwiftUI

struct LoginView: View {
    @EnvironmentObject var authManager: AuthManager

    var body: some View {
        VStack(spacing: 24) {
            Spacer()

            // Logo and Title
            VStack(spacing: 8) {
                Text("MicroAtom")
                    .font(.system(size: 36, weight: .bold))
                    .foregroundColor(.blue)

                Text("Sign in to continue")
                    .font(.subheadline)
                    .foregroundColor(.gray)
            }

            Spacer()

            // Social Login Buttons
            VStack(spacing: 16) {
                SocialLoginButton(
                    title: "Continue with Google",
                    iconName: "g.circle.fill",
                    backgroundColor: .white,
                    textColor: .black
                ) {
                    // In a real app, trigger Google Sign-In SDK
                }

                SocialLoginButton(
                    title: "Continue with Facebook",
                    iconName: "f.circle.fill",
                    backgroundColor: Color(red: 24/255, green: 119/255, blue: 242/255),
                    textColor: .white
                ) {
                    // In a real app, trigger Facebook Sign-In SDK
                }
            }
            .padding(.horizontal, 24)

            if authManager.isLoading {
                ProgressView()
                    .padding()
            }

            if let error = authManager.errorMessage {
                Text(error)
                    .font(.caption)
                    .foregroundColor(.red)
                    .multilineTextAlignment(.center)
                    .padding()
            }

            Spacer()

            // Terms
            Text("By signing in, you agree to our\nTerms of Service and Privacy Policy")
                .font(.caption)
                .foregroundColor(.gray)
                .multilineTextAlignment(.center)
                .padding(.bottom, 24)
        }
    }
}

struct SocialLoginButton: View {
    let title: String
    let iconName: String
    let backgroundColor: Color
    let textColor: Color
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack {
                Image(systemName: iconName)
                    .font(.title2)
                Text(title)
                    .fontWeight(.medium)
            }
            .foregroundColor(textColor)
            .frame(maxWidth: .infinity)
            .frame(height: 52)
            .background(backgroundColor)
            .cornerRadius(8)
            .shadow(color: .black.opacity(0.1), radius: 2, x: 0, y: 2)
        }
    }
}

#Preview {
    LoginView()
        .environmentObject(AuthManager.shared)
}
