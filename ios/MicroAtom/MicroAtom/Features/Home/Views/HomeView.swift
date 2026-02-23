import SwiftUI

struct HomeView: View {
    @EnvironmentObject var authManager: AuthManager

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 24) {
                    // User Avatar
                    if let avatarUrl = authManager.currentUser?.avatarUrl,
                       let url = URL(string: avatarUrl) {
                        AsyncImage(url: url) { image in
                            image
                                .resizable()
                                .aspectRatio(contentMode: .fill)
                        } placeholder: {
                            Circle()
                                .fill(Color.gray.opacity(0.3))
                        }
                        .frame(width: 100, height: 100)
                        .clipShape(Circle())
                    } else {
                        Circle()
                            .fill(Color.blue.opacity(0.2))
                            .frame(width: 100, height: 100)
                            .overlay(
                                Image(systemName: "person.fill")
                                    .font(.system(size: 40))
                                    .foregroundColor(.blue)
                            )
                    }

                    // Welcome Text
                    VStack(spacing: 4) {
                        Text("Welcome to MicroAtom")
                            .font(.title2)
                            .fontWeight(.bold)

                        Text(authManager.currentUser?.email ?? "")
                            .font(.subheadline)
                            .foregroundColor(.gray)
                    }

                    // User Info Card
                    VStack(alignment: .leading, spacing: 16) {
                        Text("User Information")
                            .font(.headline)

                        VStack(alignment: .leading, spacing: 8) {
                            InfoRow(label: "ID", value: "\(authManager.currentUser?.id ?? 0)")
                            InfoRow(label: "UUID", value: authManager.currentUser?.uuid ?? "-")
                            InfoRow(label: "Email", value: authManager.currentUser?.email ?? "-")
                            InfoRow(label: "Username", value: authManager.currentUser?.username ?? "-")
                            InfoRow(label: "Status", value: authManager.currentUser?.status ?? "-")
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(12)
                    .padding(.horizontal)

                    Spacer()
                }
                .padding(.top, 32)
            }
            .navigationTitle("MicroAtom")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        authManager.logout()
                    }) {
                        Image(systemName: "rectangle.portrait.and.arrow.right")
                            .foregroundColor(.red)
                    }
                }
            }
        }
        .task {
            if authManager.currentUser == nil {
                await authManager.loadUser()
            }
        }
    }
}

struct InfoRow: View {
    let label: String
    let value: String

    var body: some View {
        HStack {
            Text(label + ":")
                .fontWeight(.medium)
                .frame(width: 100, alignment: .leading)
            Text(value)
                .foregroundColor(.secondary)
            Spacer()
        }
    }
}

#Preview {
    HomeView()
        .environmentObject(AuthManager.shared)
}
