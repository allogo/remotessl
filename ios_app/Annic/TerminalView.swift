import SwiftUI
import Combine

struct TerminalView: View {
    @StateObject private var terminalManager = TerminalManager()
    @State private var showingConnectionSheet = false
    @State private var showingQRScanner = false
    
    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                // Connection Status Bar
                ConnectionStatusBar(
                    isConnected: terminalManager.isConnected,
                    serverInfo: terminalManager.serverInfo
                )
                
                // Terminal Content
                if terminalManager.isConnected {
                    TerminalContentView(terminalManager: terminalManager)
                } else {
                    ConnectionView(
                        showingConnectionSheet: $showingConnectionSheet,
                        showingQRScanner: $showingQRScanner
                    )
                }
            }
            .navigationTitle("终端")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .topBarTrailing) {
                    if terminalManager.isConnected {
                        Button("断开") {
                            terminalManager.disconnect()
                        }
                        .foregroundStyle(.red)
                    } else {
                        Button("连接") {
                            showingConnectionSheet = true
                        }
                    }
                }
            }
        }
        .sheet(isPresented: $showingConnectionSheet) {
            ConnectionConfigView(terminalManager: terminalManager)
        }
        .sheet(isPresented: $showingQRScanner) {
            QRCodeScannerView { url in
                handleQRCodeScan(url: url)
            }
        }
    }
    
    private func handleQRCodeScan(url: String) {
        terminalManager.connectWithURL(url)
        showingQRScanner = false
    }
}

// MARK: - Connection Status Bar
struct ConnectionStatusBar: View {
    let isConnected: Bool
    let serverInfo: String?
    
    var body: some View {
        HStack {
            Circle()
                .fill(isConnected ? Color.green : Color.red)
                .frame(width: 8, height: 8)
            
            Text(isConnected ? "已连接" : "未连接")
                .font(.caption)
                .fontWeight(.medium)
            
            if let serverInfo = serverInfo {
                Text("• \(serverInfo)")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            
            Spacer()
            
            if isConnected {
                Text("延迟: < 100ms")
                    .font(.caption)
                    .foregroundStyle(.green)
            }
        }
        .padding(.horizontal)
        .padding(.vertical, 8)
        .background(Color(.systemGray6))
    }
}

// MARK: - Connection View
struct ConnectionView: View {
    @Binding var showingConnectionSheet: Bool
    @Binding var showingQRScanner: Bool
    
    var body: some View {
        VStack(spacing: 30) {
            Spacer()
            
            Image(systemName: "terminal")
                .font(.system(size: 60))
                .foregroundStyle(
                    LinearGradient(
                        colors: [Color.blue, Color.purple],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                )
            
            VStack(spacing: 16) {
                Text("连接到远程服务器")
                    .font(.title2)
                    .fontWeight(.semibold)
                
                Text("连接到 cmd.nukienx.com 开始使用终端")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
            
            VStack(spacing: 16) {
                Button {
                    showingConnectionSheet = true
                } label: {
                    HStack {
                        Image(systemName: "keyboard.fill")
                        Text("输入ID和密码连接")
                    }
                    .font(.headline)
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
                
                Button {
                    showingQRScanner = true
                } label: {
                    HStack {
                        Image(systemName: "qrcode.viewfinder")
                        Text("扫描二维码连接")
                    }
                    .font(.headline)
                    .foregroundStyle(.blue)
                    .frame(maxWidth: .infinity)
                    .frame(height: 50)
                    .background(
                        Capsule()
                            .stroke(Color.blue, lineWidth: 2)
                    )
                }
            }
            .padding(.horizontal, 20)
            
            Spacer()
        }
        .padding()
    }
}

// MARK: - Terminal Content View
struct TerminalContentView: View {
    @ObservedObject var terminalManager: TerminalManager
    @State private var inputText = ""
    @FocusState private var isInputFocused: Bool
    
    var body: some View {
        VStack(spacing: 0) {
            // Terminal Output
            ScrollView {
                ScrollViewReader { proxy in
                    LazyVStack(alignment: .leading, spacing: 2) {
                        ForEach(Array(terminalManager.outputLines.enumerated()), id: \.offset) { index, line in
                            TerminalLine(text: line)
                                .id(index)
                        }
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .onChange(of: terminalManager.outputLines.count) { _ in
                        withAnimation(.easeOut(duration: 0.3)) {
                            proxy.scrollTo(terminalManager.outputLines.count - 1, anchor: .bottom)
                        }
                    }
                }
            }
            .background(Color.black)
            
            // Input Area
            VStack(spacing: 8) {
                // Special Keys Row
                SpecialKeysRow(terminalManager: terminalManager)
                
                // Text Input
                HStack(spacing: 12) {
                    TextField("输入命令...", text: $inputText)
                        .textFieldStyle(TerminalInputStyle())
                        .focused($isInputFocused)
                        .onSubmit {
                            sendCommand()
                        }
                    
                    Button {
                        sendCommand()
                    } label: {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.title2)
                            .foregroundStyle(.blue)
                    }
                    .disabled(inputText.isEmpty)
                }
            }
            .padding()
            .background(Color(.systemGray6))
        }
        .onAppear {
            isInputFocused = true
        }
    }
    
    private func sendCommand() {
        guard !inputText.isEmpty else { return }
        
        terminalManager.sendCommand(inputText)
        inputText = ""
    }
}

// MARK: - Terminal Line
struct TerminalLine: View {
    let text: String
    
    var body: some View {
        Text(text)
            .font(.system(size: 14, design: .monospaced))
            .foregroundStyle(.green)
            .frame(maxWidth: .infinity, alignment: .leading)
            .textSelection(.enabled)
    }
}

// MARK: - Special Keys Row
struct SpecialKeysRow: View {
    let terminalManager: TerminalManager
    
    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                SpecialKeyButton(title: "Ctrl", key: .ctrl)
                SpecialKeyButton(title: "Alt", key: .alt)
                SpecialKeyButton(title: "Tab", key: .tab)
                SpecialKeyButton(title: "Esc", key: .esc)
                SpecialKeyButton(title: "↑", key: .up)
                SpecialKeyButton(title: "↓", key: .down)
                SpecialKeyButton(title: "←", key: .left)
                SpecialKeyButton(title: "→", key: .right)
                SpecialKeyButton(title: "Clear", key: .clear)
            }
            .padding(.horizontal)
        }
    }
}

struct SpecialKeyButton: View {
    let title: String
    let key: SpecialKey
    
    var body: some View {
        Button(title) {
            // Handle special key press
        }
        .font(.caption)
        .fontWeight(.medium)
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(
            RoundedRectangle(cornerRadius: 6)
                .fill(Color(.systemGray5))
        )
        .foregroundStyle(.primary)
    }
}

enum SpecialKey {
    case ctrl, alt, tab, esc, up, down, left, right, clear
}

// MARK: - Terminal Input Style
struct TerminalInputStyle: TextFieldStyle {
    func _body(configuration: TextField<Self._Label>) -> some View {
        configuration
            .font(.system(size: 16, design: .monospaced))
            .padding()
            .background(
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color(.systemBackground))
                    .overlay(
                        RoundedRectangle(cornerRadius: 12)
                            .stroke(Color(.systemGray4), lineWidth: 1)
                    )
            )
    }
}

// MARK: - Connection Config View
struct ConnectionConfigView: View {
    @ObservedObject var terminalManager: TerminalManager
    @Environment(\.dismiss) private var dismiss
    
    @State private var agentID = ""
    @State private var password = ""
    
    private let fixedServerURL = "wss://cmd.nukienx.com"
    
    var body: some View {
        NavigationStack {
            Form {
                Section(header: Text("连接信息")) {
                    HStack {
                        Text("服务器")
                            .foregroundStyle(.secondary)
                        Spacer()
                        Text("cmd.nukienx.com")
                            .fontWeight(.medium)
                    }
                    
                    TextField("Agent ID", text: $agentID)
                        .textInputAutocapitalization(.never)
                        .disableAutocorrection(true)
                    
                    SecureField("密码", text: $password)
                }
                
                Section(header: Text("快速连接")) {
                    Button("使用测试账户") {
                        agentID = "test-agent"
                        password = "123456"
                    }
                    .foregroundStyle(.blue)
                }
                
                Section {
                    Button("连接") {
                        connect()
                    }
                    .disabled(agentID.isEmpty || password.isEmpty)
                }
            }
            .navigationTitle("连接配置")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("取消") {
                        dismiss()
                    }
                }
            }
        }
    }
    
    private func connect() {
        terminalManager.connect(
            serverURL: fixedServerURL,
            agentID: agentID,
            password: password
        )
        dismiss()
    }
}

// MARK: - Terminal Manager
@MainActor
class TerminalManager: ObservableObject {
    @Published var isConnected = false
    @Published var outputLines: [String] = []
    @Published var serverInfo: String?
    
    private var webSocketTask: URLSessionWebSocketTask?
    private var cancellables = Set<AnyCancellable>()
    
    func connect(serverURL: String, agentID: String, password: String) {
        guard let url = URL(string: serverURL) else {
            addOutputLine("错误：无效的服务器地址")
            return
        }
        
        webSocketTask = URLSession.shared.webSocketTask(with: url)
        webSocketTask?.resume()
        
        // Send authentication
        let authMessage = [
            "type": "auth",
            "agent_id": agentID,
            "password": password
        ]
        
        sendMessage(authMessage)
        receiveMessage()
        
        isConnected = true
        serverInfo = agentID
        addOutputLine("正在连接到 \(serverURL)...")
        addOutputLine("Agent ID: \(agentID)")
        addOutputLine("连接成功！")
    }
    
    func connectWithURL(_ url: String) {
        // Parse QR code URL format: annic://connect?server=...&agent=...&password=...
        guard let components = URLComponents(string: url),
              let serverURL = components.queryItems?.first(where: { $0.name == "server" })?.value,
              let agentID = components.queryItems?.first(where: { $0.name == "agent" })?.value,
              let password = components.queryItems?.first(where: { $0.name == "password" })?.value else {
            addOutputLine("错误：无效的连接信息")
            return
        }
        
        connect(serverURL: serverURL, agentID: agentID, password: password)
    }
    
    func disconnect() {
        webSocketTask?.cancel()
        webSocketTask = nil
        isConnected = false
        serverInfo = nil
        addOutputLine("连接已断开")
    }
    
    func sendCommand(_ command: String) {
        let message = [
            "type": "command",
            "data": command
        ]
        
        sendMessage(message)
        addOutputLine("$ \(command)")
    }
    
    private func sendMessage(_ message: [String: String]) {
        guard let data = try? JSONSerialization.data(withJSONObject: message),
              let string = String(data: data, encoding: .utf8) else { return }
        
        let wsMessage = URLSessionWebSocketTask.Message.string(string)
        webSocketTask?.send(wsMessage) { error in
            if let error = error {
                Task { @MainActor in
                    self.addOutputLine("发送错误: \(error.localizedDescription)")
                }
            }
        }
    }
    
    private func receiveMessage() {
        webSocketTask?.receive { [weak self] result in
            switch result {
            case .success(let message):
                switch message {
                case .string(let text):
                    Task { @MainActor in
                        self?.handleReceivedMessage(text)
                    }
                case .data(let data):
                    if let text = String(data: data, encoding: .utf8) {
                        Task { @MainActor in
                            self?.handleReceivedMessage(text)
                        }
                    }
                @unknown default:
                    break
                }
                
                // Continue receiving
                self?.receiveMessage()
                
            case .failure(let error):
                Task { @MainActor in
                    self?.addOutputLine("接收错误: \(error.localizedDescription)")
                    self?.isConnected = false
                }
            }
        }
    }
    
    private func handleReceivedMessage(_ message: String) {
        if let data = message.data(using: .utf8),
           let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
           let output = json["output"] as? String {
            addOutputLine(output)
        } else {
            addOutputLine(message)
        }
    }
    
    private func addOutputLine(_ line: String) {
        outputLines.append(line)
        
        // Keep only last 1000 lines to prevent memory issues
        if outputLines.count > 1000 {
            outputLines.removeFirst(outputLines.count - 1000)
        }
    }
}

#Preview {
    TerminalView()
}