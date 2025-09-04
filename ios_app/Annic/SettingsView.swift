import SwiftUI

struct SettingsView: View {
    @EnvironmentObject var authManager: AuthenticationManager
    @AppStorage("terminalTheme") private var terminalTheme = "dark"
    @AppStorage("fontSize") private var fontSize = 14.0
    @AppStorage("enableNotifications") private var enableNotifications = true
    @AppStorage("enableBiometrics") private var enableBiometrics = false
    @State private var showingLogoutAlert = false
    
    var body: some View {
        NavigationStack {
            Form {
                // User Profile Section
                Section(header: Text("用户信息")) {
                    HStack {
                        Circle()
                            .fill(
                                LinearGradient(
                                    colors: [Color.blue, Color.purple],
                                    startPoint: .topLeading,
                                    endPoint: .bottomTrailing
                                )
                            )
                            .frame(width: 50, height: 50)
                            .overlay(
                                Text(authManager.user?.username.prefix(1).uppercased() ?? "A")
                                    .font(.title3)
                                    .fontWeight(.bold)
                                    .foregroundStyle(.white)
                            )
                        
                        VStack(alignment: .leading, spacing: 2) {
                            Text(authManager.user?.fullName ?? "")
                                .font(.headline)
                            
                            Text(authManager.user?.email ?? "")
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                            
                            HStack {
                                Image(systemName: memberLevelIcon())
                                    .foregroundStyle(memberLevelColor())
                                    .font(.caption)
                                
                                Text(memberLevelName())
                                    .font(.caption)
                                    .fontWeight(.medium)
                                    .foregroundStyle(memberLevelColor())
                            }
                        }
                    }
                    .padding(.vertical, 8)
                }
                
                // Membership Section
                if authManager.user?.memberLevel == 0 {
                    Section(header: Text("会员服务")) {
                        NavigationLink {
                            MembershipUpgradeView()
                        } label: {
                            HStack {
                                Image(systemName: "crown.fill")
                                    .foregroundStyle(.orange)
                                
                                VStack(alignment: .leading, spacing: 2) {
                                    Text("升级到高级版")
                                        .font(.subheadline)
                                        .fontWeight(.medium)
                                    
                                    Text("解锁更多功能和更长使用时间")
                                        .font(.caption)
                                        .foregroundStyle(.secondary)
                                }
                                
                                Spacer()
                            }
                        }
                    }
                }
                
                // Terminal Settings
                Section(header: Text("终端设置")) {
                    HStack {
                        Text("主题")
                        Spacer()
                        Picker("主题", selection: $terminalTheme) {
                            Text("深色").tag("dark")
                            Text("浅色").tag("light")
                            Text("跟随系统").tag("system")
                        }
                        .pickerStyle(.segmented)
                    }
                    
                    HStack {
                        Text("字体大小")
                        Spacer()
                        Text("\(Int(fontSize))")
                            .foregroundStyle(.secondary)
                    }
                    
                    Slider(value: $fontSize, in: 10...20, step: 1) {
                        Text("字体大小")
                    }
                    .tint(.blue)
                }
                
                // App Settings
                Section(header: Text("应用设置")) {
                    Toggle("推送通知", isOn: $enableNotifications)
                    
                    Toggle("生物识别登录", isOn: $enableBiometrics)
                }
                
                // Connection Settings
                Section(header: Text("连接设置")) {
                    NavigationLink("连接历史") {
                        ConnectionHistoryView()
                    }
                    
                    NavigationLink("服务器管理") {
                        ServerManagementView()
                    }
                    
                    Button("清除缓存") {
                        clearCache()
                    }
                    .foregroundStyle(.orange)
                }
                
                // Support & Info
                Section(header: Text("帮助与支持")) {
                    NavigationLink("使用教程") {
                        TutorialView()
                    }
                    
                    NavigationLink("常见问题") {
                        FAQView()
                    }
                    
                    Button("联系客服") {
                        openSupport()
                    }
                    
                    NavigationLink("关于 Annic") {
                        AboutView()
                    }
                }
                
                // Account Actions
                Section {
                    Button("退出登录") {
                        showingLogoutAlert = true
                    }
                    .foregroundStyle(.red)
                    .fontWeight(.medium)
                }
            }
            .navigationTitle("设置")
            .navigationBarTitleDisplayMode(.large)
        }
        .alert("退出登录", isPresented: $showingLogoutAlert) {
            Button("取消", role: .cancel) { }
            Button("确认退出", role: .destructive) {
                authManager.logout()
            }
        } message: {
            Text("确定要退出登录吗？")
        }
    }
    
    private func memberLevelName() -> String {
        switch authManager.user?.memberLevel ?? 0 {
        case 1: return "高级版"
        case 2: return "企业版"
        default: return "免费版"
        }
    }
    
    private func memberLevelColor() -> Color {
        switch authManager.user?.memberLevel ?? 0 {
        case 1: return .blue
        case 2: return .orange
        default: return .gray
        }
    }
    
    private func memberLevelIcon() -> String {
        switch authManager.user?.memberLevel ?? 0 {
        case 1: return "crown.fill"
        case 2: return "building.2.fill"
        default: return "person.fill"
        }
    }
    
    private func clearCache() {
        URLCache.shared.removeAllCachedResponses()
    }
    
    private func openSupport() {
        if let url = URL(string: "mailto:support@annic.com") {
            UIApplication.shared.open(url)
        }
    }
}

// MARK: - Membership Upgrade View
struct MembershipUpgradeView: View {
    @State private var selectedPlan = "premium"
    @State private var isYearly = false
    
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                // Header
                VStack(spacing: 16) {
                    Image(systemName: "crown.fill")
                        .font(.system(size: 50))
                        .foregroundStyle(
                            LinearGradient(
                                colors: [Color.orange, Color.red],
                                startPoint: .topLeading,
                                endPoint: .bottomTrailing
                            )
                        )
                    
                    Text("升级到高级版")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                    
                    Text("解锁所有功能，享受更好的使用体验")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                }
                .padding(.top)
                
                // Plan Toggle
                Picker("计费周期", selection: $isYearly) {
                    Text("月付").tag(false)
                    Text("年付 (8折优惠)").tag(true)
                }
                .pickerStyle(.segmented)
                .padding(.horizontal)
                
                // Features List
                VStack(spacing: 16) {
                    FeatureRow(
                        icon: "clock.fill",
                        title: "每日8小时使用时长",
                        description: "相比免费版的1小时大幅提升"
                    )
                    
                    FeatureRow(
                        icon: "devices.fill",
                        title: "全平台客户端",
                        description: "iOS、Android、macOS、Windows"
                    )
                    
                    FeatureRow(
                        icon: "person.fill.questionmark",
                        title: "优先技术支持",
                        description: "7×24小时在线客服"
                    )
                    
                    FeatureRow(
                        icon: "chart.bar.fill",
                        title: "详细使用分析",
                        description: "深度使用统计和分析报告"
                    )
                    
                    FeatureRow(
                        icon: "paintbrush.fill",
                        title: "自定义主题",
                        description: "多种终端主题和个性化设置"
                    )
                    
                    FeatureRow(
                        icon: "folder.fill",
                        title: "文件传输功能",
                        description: "便捷的文件上传下载"
                    )
                }
                .padding(.horizontal)
                
                // Pricing
                VStack(spacing: 16) {
                    HStack {
                        VStack(alignment: .leading) {
                            Text(isYearly ? "¥159.9/年" : "¥19.9/月")
                                .font(.largeTitle)
                                .fontWeight(.bold)
                                .foregroundStyle(.blue)
                            
                            if isYearly {
                                Text("相当于 ¥13.3/月")
                                    .font(.subheadline)
                                    .foregroundStyle(.green)
                            }
                        }
                        
                        Spacer()
                    }
                    .padding()
                    .background(
                        RoundedRectangle(cornerRadius: 12)
                            .fill(Color(.systemGray6))
                    )
                    
                    Button {
                        // Handle payment
                    } label: {
                        Text("立即升级")
                            .font(.headline)
                            .fontWeight(.semibold)
                            .foregroundStyle(.white)
                            .frame(maxWidth: .infinity)
                            .frame(height: 50)
                            .background(
                                LinearGradient(
                                    colors: [Color.blue, Color.purple],
                                    startPoint: .leading,
                                    endPoint: .trailing
                                )
                            )
                            .clipShape(Capsule())
                    }
                    
                    Text("支持支付宝、微信支付 • 7天无理由退款")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                }
                .padding(.horizontal)
                
                Spacer()
            }
        }
        .navigationTitle("升级会员")
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct FeatureRow: View {
    let icon: String
    let title: String
    let description: String
    
    var body: some View {
        HStack(spacing: 16) {
            Image(systemName: icon)
                .font(.title2)
                .foregroundStyle(.blue)
                .frame(width: 30)
            
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                Text(description)
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            
            Spacer()
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 12)
                .fill(Color(.systemBackground))
                .shadow(color: Color.black.opacity(0.05), radius: 2, x: 0, y: 1)
        )
    }
}

// MARK: - Placeholder Views
struct ConnectionHistoryView: View {
    var body: some View {
        List {
            Text("连接历史功能开发中...")
                .foregroundStyle(.secondary)
        }
        .navigationTitle("连接历史")
    }
}

struct ServerManagementView: View {
    var body: some View {
        List {
            Text("服务器管理功能开发中...")
                .foregroundStyle(.secondary)
        }
        .navigationTitle("服务器管理")
    }
}

struct TutorialView: View {
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                Text("欢迎使用 Annic")
                    .font(.largeTitle)
                    .fontWeight(.bold)
                
                Text("Annic 是一款专业的远程终端应用，让您可以随时随地访问远程服务器。")
                    .font(.body)
                
                Text("基本使用")
                    .font(.title2)
                    .fontWeight(.semibold)
                
                Text("1. 点击'终端'标签页\n2. 选择连接方式（手动输入或扫码）\n3. 输入连接信息\n4. 开始使用终端")
                    .font(.body)
                
                Spacer()
            }
            .padding()
        }
        .navigationTitle("使用教程")
    }
}

struct FAQView: View {
    var body: some View {
        List {
            Text("常见问题功能开发中...")
                .foregroundStyle(.secondary)
        }
        .navigationTitle("常见问题")
    }
}

struct AboutView: View {
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                Image(systemName: "terminal.fill")
                    .font(.system(size: 60))
                    .foregroundStyle(
                        LinearGradient(
                            colors: [Color.blue, Color.purple],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
                
                VStack(spacing: 8) {
                    Text("Annic")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                    
                    Text("版本 2.0.0")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                
                Text("专业的远程终端服务")
                    .font(.headline)
                
                VStack(alignment: .leading, spacing: 12) {
                    Text("Annic 是一款现代化的远程终端应用，为开发者和系统管理员提供安全、高效的远程访问解决方案。")
                    
                    Text("主要特性：")
                        .fontWeight(.semibold)
                    
                    Text("• 跨平台支持\n• 端到端加密\n• 美观的用户界面\n• 实时连接状态\n• 完整的使用统计")
                }
                .font(.body)
                
                Spacer()
            }
            .padding()
        }
        .navigationTitle("关于")
    }
}

#Preview {
    SettingsView()
        .environmentObject(AuthenticationManager())
}