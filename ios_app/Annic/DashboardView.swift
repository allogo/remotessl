import SwiftUI
import Charts

struct DashboardView: View {
    @EnvironmentObject var authManager: AuthenticationManager
    @StateObject private var usageManager = UsageManager()
    @State private var showingQRScanner = false
    
    var body: some View {
        NavigationStack {
            ScrollView {
                LazyVStack(spacing: 20) {
                    // User Info Card
                    UserInfoCard()
                    
                    // Quick Actions
                    QuickActionsCard()
                    
                    // Usage Stats
                    UsageStatsCard(usageData: usageManager.usageData)
                    
                    // Usage Chart
                    UsageChartCard(weeklyData: usageManager.weeklyUsage)
                    
                    // Recent Sessions
                    RecentSessionsCard(sessions: usageManager.recentSessions)
                }
                .padding()
            }
            .refreshable {
                await usageManager.refreshData()
            }
            .navigationTitle("仪表板")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        showingQRScanner = true
                    } label: {
                        Image(systemName: "qrcode.viewfinder")
                            .font(.title2)
                    }
                }
            }
        }
        .sheet(isPresented: $showingQRScanner) {
            QRCodeScannerView { url in
                handleQRCodeScan(url: url)
            }
        }
        .task {
            await usageManager.loadData()
        }
    }
    
    private func handleQRCodeScan(url: String) {
        print("Scanned URL: \(url)")
        showingQRScanner = false
    }
}

// MARK: - User Info Card
struct UserInfoCard: View {
    @EnvironmentObject var authManager: AuthenticationManager
    
    var body: some View {
        Card {
            HStack(spacing: 16) {
                // Avatar
                Circle()
                    .fill(
                        LinearGradient(
                            colors: [Color.blue, Color.purple],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
                    .frame(width: 60, height: 60)
                    .overlay(
                        Text(authManager.user?.username.prefix(1).uppercased() ?? "A")
                            .font(.title2)
                            .fontWeight(.bold)
                            .foregroundStyle(.white)
                    )
                
                VStack(alignment: .leading, spacing: 4) {
                    Text(authManager.user?.fullName ?? "")
                        .font(.headline)
                        .fontWeight(.semibold)
                    
                    Text(authManager.user?.email ?? "")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                    
                    HStack {
                        Image(systemName: memberLevelIcon())
                            .foregroundStyle(memberLevelColor())
                        
                        Text(memberLevelName())
                            .font(.caption)
                            .fontWeight(.medium)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 2)
                            .background(
                                Capsule()
                                    .fill(memberLevelColor().opacity(0.1))
                            )
                            .foregroundStyle(memberLevelColor())
                    }
                }
                
                Spacer()
            }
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
}

// MARK: - Quick Actions Card
struct QuickActionsCard: View {
    var body: some View {
        Card {
            VStack(alignment: .leading, spacing: 16) {
                Text("快速操作")
                    .font(.headline)
                    .fontWeight(.semibold)
                
                LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 2), spacing: 12) {
                    QuickActionButton(
                        icon: "play.circle.fill",
                        title: "开始会话",
                        color: .green
                    ) {
                        // Start new session
                    }
                    
                    QuickActionButton(
                        icon: "qrcode.viewfinder",
                        title: "扫码连接",
                        color: .blue
                    ) {
                        // Scan QR code
                    }
                    
                    QuickActionButton(
                        icon: "doc.text.fill",
                        title: "会话历史",
                        color: .orange
                    ) {
                        // View history
                    }
                    
                    QuickActionButton(
                        icon: "arrow.up.circle.fill",
                        title: "升级会员",
                        color: .purple
                    ) {
                        // Upgrade membership
                    }
                }
            }
        }
    }
}

struct QuickActionButton: View {
    let icon: String
    let title: String
    let color: Color
    let action: () -> Void
    
    var body: some View {
        Button(action: action) {
            VStack(spacing: 8) {
                Image(systemName: icon)
                    .font(.title2)
                    .foregroundStyle(color)
                
                Text(title)
                    .font(.caption)
                    .fontWeight(.medium)
                    .foregroundStyle(.primary)
                    .multilineTextAlignment(.center)
            }
            .frame(height: 60)
            .frame(maxWidth: .infinity)
            .background(
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color(.systemGray6))
            )
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Usage Stats Card
struct UsageStatsCard: View {
    let usageData: UsageData
    
    var body: some View {
        Card {
            VStack(alignment: .leading, spacing: 16) {
                Text("使用统计")
                    .font(.headline)
                    .fontWeight(.semibold)
                
                // Daily quota
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Text("今日配额")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                        
                        Spacer()
                        
                        Text("\(usageData.todayUsage)/\(usageData.dailyQuota == -1 ? "∞" : "\(usageData.dailyQuota)") 分钟")
                            .font(.subheadline)
                            .fontWeight(.medium)
                    }
                    
                    ProgressView(value: quotaProgress(), total: 1.0)
                        .progressViewStyle(LinearProgressViewStyle(tint: quotaColor()))
                }
                
                // Stats grid
                LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 3), spacing: 16) {
                    StatItem(title: "今日", value: "\(usageData.todayUsage)min", color: .blue)
                    StatItem(title: "本月", value: "\(usageData.monthUsage)min", color: .green)
                    StatItem(title: "总计", value: "\(usageData.totalUsage)min", color: .purple)
                }
            }
        }
    }
    
    private func quotaProgress() -> Double {
        guard usageData.dailyQuota != -1 else { return 1.0 }
        return Double(usageData.todayUsage) / Double(usageData.dailyQuota)
    }
    
    private func quotaColor() -> Color {
        let progress = quotaProgress()
        if progress > 0.8 {
            return .red
        } else if progress > 0.6 {
            return .orange
        } else {
            return .green
        }
    }
}

struct StatItem: View {
    let title: String
    let value: String
    let color: Color
    
    var body: some View {
        VStack(spacing: 4) {
            Text(value)
                .font(.headline)
                .fontWeight(.bold)
                .foregroundStyle(color)
            
            Text(title)
                .font(.caption)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 8)
        .background(
            RoundedRectangle(cornerRadius: 8)
                .fill(color.opacity(0.1))
        )
    }
}

// MARK: - Usage Chart Card
struct UsageChartCard: View {
    let weeklyData: [DailyUsage]
    
    var body: some View {
        Card {
            VStack(alignment: .leading, spacing: 16) {
                Text("使用趋势")
                    .font(.headline)
                    .fontWeight(.semibold)
                
                Chart(weeklyData) { item in
                    BarMark(
                        x: .value("日期", item.date, unit: .day),
                        y: .value("使用时长", item.minutes)
                    )
                    .foregroundStyle(
                        LinearGradient(
                            colors: [Color.blue.opacity(0.8), Color.blue.opacity(0.4)],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                    )
                    .cornerRadius(4)
                }
                .frame(height: 120)
                .chartXAxis {
                    AxisMarks(values: .stride(by: .day)) { value in
                        AxisGridLine()
                        AxisTick()
                        AxisValueLabel(format: .dateTime.weekday(.abbreviated))
                    }
                }
                .chartYAxis {
                    AxisMarks(position: .leading)
                }
            }
        }
    }
}

// MARK: - Recent Sessions Card
struct RecentSessionsCard: View {
    let sessions: [SessionRecord]
    
    var body: some View {
        Card {
            VStack(alignment: .leading, spacing: 16) {
                Text("最近会话")
                    .font(.headline)
                    .fontWeight(.semibold)
                
                if sessions.isEmpty {
                    Text("暂无会话记录")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 20)
                } else {
                    LazyVStack(spacing: 12) {
                        ForEach(sessions, id: \.id) { session in
                            SessionRow(session: session)
                        }
                    }
                }
            }
        }
    }
}

struct SessionRow: View {
    let session: SessionRecord
    
    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(session.startTime, style: .date)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                Text("\(session.duration) 分钟")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            
            Spacer()
            
            Circle()
                .fill(session.isActive ? Color.green : Color.gray)
                .frame(width: 8, height: 8)
        }
        .padding(.vertical, 4)
    }
}

// MARK: - Card Container
struct Card<Content: View>: View {
    let content: Content
    
    init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }
    
    var body: some View {
        content
            .padding()
            .background(
                RoundedRectangle(cornerRadius: 16)
                    .fill(Color(.systemBackground))
                    .shadow(color: Color.black.opacity(0.05), radius: 8, x: 0, y: 2)
            )
    }
}

// MARK: - Data Models
struct UsageData {
    let todayUsage: Int
    let monthUsage: Int
    let totalUsage: Int
    let dailyQuota: Int // -1 for unlimited
}

struct DailyUsage: Identifiable {
    let id = UUID()
    let date: Date
    let minutes: Int
}

struct SessionRecord: Identifiable {
    let id: String
    let startTime: Date
    let duration: Int
    let isActive: Bool
}

// MARK: - Usage Manager
@MainActor
class UsageManager: ObservableObject {
    @Published var usageData = UsageData(todayUsage: 0, monthUsage: 0, totalUsage: 0, dailyQuota: 60)
    @Published var weeklyUsage: [DailyUsage] = []
    @Published var recentSessions: [SessionRecord] = []
    
    func loadData() async {
        // Simulate loading data from API
        usageData = UsageData(
            todayUsage: 45,
            monthUsage: 320,
            totalUsage: 1250,
            dailyQuota: 60
        )
        
        // Generate mock weekly data
        let calendar = Calendar.current
        weeklyUsage = (0..<7).map { dayOffset in
            let date = calendar.date(byAdding: .day, value: -dayOffset, to: Date()) ?? Date()
            return DailyUsage(date: date, minutes: Int.random(in: 20...80))
        }.reversed()
        
        // Mock recent sessions
        recentSessions = [
            SessionRecord(id: "1", startTime: Date().addingTimeInterval(-3600), duration: 45, isActive: false),
            SessionRecord(id: "2", startTime: Date().addingTimeInterval(-7200), duration: 30, isActive: false),
            SessionRecord(id: "3", startTime: Date().addingTimeInterval(-86400), duration: 60, isActive: false)
        ]
    }
    
    func refreshData() async {
        await loadData()
    }
}

#Preview {
    DashboardView()
        .environmentObject(AuthenticationManager())
}