import SwiftUI

@main
struct AnnicApp: App {
    @StateObject private var authManager = AuthenticationManager()
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(authManager)
                .task {
                    authManager.checkAuthenticationStatus()
                }
        }
    }
}

// MARK: - Authentication Manager
@MainActor
class AuthenticationManager: ObservableObject {
    @Published var isAuthenticated = false
    @Published var user: User?
    @Published var isLoading = false
    
    private let baseURL = "https://your-api-domain.com/web_system/api"
    
    struct User: Codable {
        let id: Int
        let email: String
        let username: String
        let fullName: String
        let memberLevel: Int
        
        enum CodingKeys: String, CodingKey {
            case id, email, username
            case fullName = "full_name"
            case memberLevel = "member_level"
        }
    }
    
    func checkAuthenticationStatus() {
        if let userData = UserDefaults.standard.data(forKey: "user"),
           let user = try? JSONDecoder().decode(User.self, from: userData) {
            self.user = user
            self.isAuthenticated = true
        }
    }
    
    func login(email: String, password: String) async -> Result<User, Error> {
        isLoading = true
        defer { isLoading = false }
        
        let request = [
            "action": "login",
            "email": email,
            "password": password
        ]
        
        do {
            guard let url = URL(string: "\(baseURL)/auth.php") else {
                throw AuthError.invalidURL
            }
            
            var urlRequest = URLRequest(url: url)
            urlRequest.httpMethod = "POST"
            urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
            urlRequest.httpBody = try JSONSerialization.data(withJSONObject: request)
            
            let (data, _) = try await URLSession.shared.data(for: urlRequest)
            let response = try JSONSerialization.jsonObject(with: data) as? [String: Any]
            
            if let success = response?["success"] as? Bool, success,
               let userData = response?["user"] as? [String: Any],
               let userJson = try? JSONSerialization.data(withJSONObject: userData),
               let user = try? JSONDecoder().decode(User.self, from: userJson) {
                
                self.user = user
                self.isAuthenticated = true
                
                // Save user info locally
                if let encodedUser = try? JSONEncoder().encode(user) {
                    UserDefaults.standard.set(encodedUser, forKey: "user")
                }
                
                return .success(user)
            } else {
                let message = response?["message"] as? String ?? "Login failed"
                return .failure(AuthError.loginFailed(message))
            }
        } catch {
            return .failure(error)
        }
    }
    
    func register(email: String, password: String, username: String, fullName: String) async -> Result<String, Error> {
        isLoading = true
        defer { isLoading = false }
        
        let request = [
            "action": "register",
            "email": email,
            "password": password,
            "username": username,
            "full_name": fullName
        ]
        
        do {
            guard let url = URL(string: "\(baseURL)/auth.php") else {
                throw AuthError.invalidURL
            }
            
            var urlRequest = URLRequest(url: url)
            urlRequest.httpMethod = "POST"
            urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
            urlRequest.httpBody = try JSONSerialization.data(withJSONObject: request)
            
            let (data, _) = try await URLSession.shared.data(for: urlRequest)
            let response = try JSONSerialization.jsonObject(with: data) as? [String: Any]
            
            if let success = response?["success"] as? Bool, success {
                let message = response?["message"] as? String ?? "Registration successful"
                return .success(message)
            } else {
                let message = response?["message"] as? String ?? "Registration failed"
                return .failure(AuthError.registrationFailed(message))
            }
        } catch {
            return .failure(error)
        }
    }
    
    func logout() {
        user = nil
        isAuthenticated = false
        UserDefaults.standard.removeObject(forKey: "user")
    }
}

enum AuthError: LocalizedError {
    case invalidURL
    case loginFailed(String)
    case registrationFailed(String)
    
    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL"
        case .loginFailed(let message):
            return message
        case .registrationFailed(let message):
            return message
        }
    }
}