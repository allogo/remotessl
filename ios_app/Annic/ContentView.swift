import SwiftUI

struct ContentView: View {
    @EnvironmentObject var authManager: AuthenticationManager
    
    var body: some View {
        Group {
            if authManager.isAuthenticated {
                MainTabView()
            } else {
                AuthenticationView()
            }
        }
        .animation(.easeInOut(duration: 0.5), value: authManager.isAuthenticated)
    }
}

// MARK: - Authentication View
struct AuthenticationView: View {
    @State private var isLoginMode = true
    @State private var email = ""
    @State private var password = ""
    @State private var username = ""
    @State private var fullName = ""
    @State private var showingAlert = false
    @State private var alertMessage = ""
    @EnvironmentObject var authManager: AuthenticationManager
    
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 30) {
                    // Logo and Title
                    VStack(spacing: 20) {
                        Image(systemName: "terminal.fill")
                            .font(.system(size: 60))
                            .foregroundStyle(
                                LinearGradient(
                                    colors: [Color.blue, Color.purple],
                                    startPoint: .topLeading,
                                    endPoint: .bottomTrailing
                                )
                            )
                        
                        Text("Annic")
                            .font(.largeTitle)
                            .fontWeight(.bold)
                            .foregroundStyle(
                                LinearGradient(
                                    colors: [Color.blue, Color.purple],
                                    startPoint: .topLeading,
                                    endPoint: .bottomTrailing
                                )
                            )
                        
                        Text(isLoginMode ? "欢迎回来" : "创建账户")
                            .font(.title2)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.top, 50)
                    
                    // Form
                    VStack(spacing: 16) {
                        if !isLoginMode {
                            TextField("姓名", text: $fullName)
                                .textFieldStyle(ModernTextFieldStyle())
                            
                            TextField("用户名", text: $username)
                                .textFieldStyle(ModernTextFieldStyle())
                                .textInputAutocapitalization(.never)
                        }
                        
                        TextField("邮箱", text: $email)
                            .textFieldStyle(ModernTextFieldStyle())
                            .textInputAutocapitalization(.never)
                            .keyboardType(.emailAddress)
                        
                        SecureField("密码", text: $password)
                            .textFieldStyle(ModernTextFieldStyle())
                    }
                    .padding(.horizontal, 20)
                    
                    // Action Button
                    Button {
                        Task {
                            if isLoginMode {
                                await handleLogin()
                            } else {
                                await handleRegister()
                            }
                        }
                    } label: {
                        HStack {
                            if authManager.isLoading {
                                ProgressView()
                                    .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                    .scaleEffect(0.8)
                            }
                            
                            Text(isLoginMode ? "登录" : "注册")
                                .fontWeight(.semibold)
                        }
                        .frame(maxWidth: .infinity)
                        .frame(height: 50)
                        .background(
                            LinearGradient(
                                colors: [Color.blue, Color.purple],
                                startPoint: .leading,
                                endPoint: .trailing
                            )
                        )
                        .foregroundStyle(.white)
                        .clipShape(Capsule())
                    }
                    .disabled(authManager.isLoading || !isFormValid)
                    .padding(.horizontal, 20)
                    
                    // Test Account Button
                    Button {
                        useTestAccount()
                    } label: {
                        Text("使用测试账号登录")
                            .font(.subheadline)
                            .fontWeight(.medium)
                            .foregroundStyle(.white)
                            .frame(maxWidth: .infinity)
                            .frame(height: 44)
                            .background(
                                LinearGradient(
                                    colors: [Color.green, Color.blue],
                                    startPoint: .leading,
                                    endPoint: .trailing
                                )
                            )
                            .clipShape(Capsule())
                    }
                    .padding(.horizontal, 20)
                    
                    // Toggle Mode
                    Button {
                        isLoginMode.toggle()
                        clearFields()
                    } label: {
                        Text(isLoginMode ? "没有账户？立即注册" : "已有账户？立即登录")
                            .foregroundStyle(.blue)
                    }
                    
                    Spacer()
                }
            }
            .toolbar(.hidden, for: .navigationBar)
        }
        .alert("提示", isPresented: $showingAlert) {
            Button("确定", role: .cancel) { }
        } message: {
            Text(alertMessage)
        }
    }
    
    private var isFormValid: Bool {
        !email.isEmpty && !password.isEmpty && (isLoginMode || (!username.isEmpty && !fullName.isEmpty))
    }
    
    private func handleLogin() async {
        let result = await authManager.login(email: email, password: password)
        
        switch result {
        case .success:
            break // Authentication manager will handle the state change
        case .failure(let error):
            alertMessage = error.localizedDescription
            showingAlert = true
        }
    }
    
    private func handleRegister() async {
        let result = await authManager.register(
            email: email,
            password: password,
            username: username,
            fullName: fullName
        )
        
        switch result {
        case .success(let message):
            alertMessage = message
            showingAlert = true
            isLoginMode = true
            clearFields()
        case .failure(let error):
            alertMessage = error.localizedDescription
            showingAlert = true
        }
    }
    
    private func clearFields() {
        email = ""
        password = ""
        username = ""
        fullName = ""
    }
    
    private func useTestAccount() {
        // 创建测试用户并直接登录
        let testUser = AuthenticationManager.User(
            id: 999,
            email: "test@annic.com",
            username: "testuser",
            fullName: "测试用户",
            memberLevel: 1 // 高级版测试账户
        )
        
        authManager.user = testUser
        authManager.isAuthenticated = true
        
        // 保存测试用户信息
        if let encodedUser = try? JSONEncoder().encode(testUser) {
            UserDefaults.standard.set(encodedUser, forKey: "user")
        }
    }
}

// MARK: - Main Tab View
struct MainTabView: View {
    var body: some View {
        TabView {
            DashboardView()
                .tabItem {
                    Label("首页", systemImage: "house.fill")
                }
            
            TerminalView()
                .tabItem {
                    Label("终端", systemImage: "terminal.fill")
                }
            
            SettingsView()
                .tabItem {
                    Label("设置", systemImage: "gearshape.fill")
                }
        }
        .tint(.blue)
    }
}

// MARK: - Modern Text Field Style
struct ModernTextFieldStyle: TextFieldStyle {
    func _body(configuration: TextField<Self._Label>) -> some View {
        configuration
            .padding()
            .background(
                RoundedRectangle(cornerRadius: 15)
                    .fill(Color(.systemGray6))
            )
            .overlay(
                RoundedRectangle(cornerRadius: 15)
                    .stroke(Color(.systemGray4), lineWidth: 1)
            )
    }
}

#Preview {
    ContentView()
        .environmentObject(AuthenticationManager())
}