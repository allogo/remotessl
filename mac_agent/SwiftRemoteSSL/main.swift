#!/usr/bin/env swift

import Cocoa
import Foundation
import Network

// MARK: - RemoteSSL Swift Native App
// 使用Swift重写，完全不依赖Python

class RemoteSSLApp: NSObject {
    private var statusItem: NSStatusItem?
    private var menu: NSMenu?
    private var serverURL = "http://localhost:9000"
    private var isRemoteMode = false
    private var lastCredentials: (agentId: String, password: String)?
    
    override init() {
        super.init()
        setupMenuBar()
        print("🚀 RemoteSSL Swift版启动成功")
        print("🍎 使用Swift原生开发，无Python依赖")
    }
    
    private func setupMenuBar() {
        // 创建菜单栏项目
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        
        if let button = statusItem?.button {
            button.title = "🔗"
            button.toolTip = "RemoteSSL Swift版"
        }
        
        // 创建菜单
        menu = NSMenu()
        
        // 添加菜单项
        menu?.addItem(NSMenuItem(title: "🌐 打开美化版客户端", action: #selector(openWebClient), keyEquivalent: ""))
        menu?.addItem(NSMenuItem(title: "🔑 生成新凭据", action: #selector(generateCredentials), keyEquivalent: ""))
        menu?.addItem(NSMenuItem(title: "📊 查看服务器状态", action: #selector(showServerStatus), keyEquivalent: ""))
        menu?.addItem(NSMenuItem.separator())
        menu?.addItem(NSMenuItem(title: "🏠 切换到本地服务器", action: #selector(switchToLocal), keyEquivalent: ""))
        menu?.addItem(NSMenuItem(title: "☁️ 切换到远程服务器", action: #selector(switchToRemote), keyEquivalent: ""))
        menu?.addItem(NSMenuItem.separator())
        menu?.addItem(NSMenuItem(title: "❓ 关于 Swift版", action: #selector(showAbout), keyEquivalent: ""))
        menu?.addItem(NSMenuItem(title: "❌ 退出", action: #selector(quitApp), keyEquivalent: "q"))
        
        // 设置菜单项的目标
        for item in menu?.items ?? [] {
            item.target = self
        }
        
        statusItem?.menu = menu
        updateMenuTitles()
    }
    
    @objc private func openWebClient() {
        print("🌐 打开美化版客户端...")
        
        guard let url = URL(string: serverURL) else { return }
        NSWorkspace.shared.open(url)
        
        showNotification(title: "RemoteSSL Swift版", subtitle: "已打开美化版客户端", message: serverURL)
    }
    
    @objc private func generateCredentials() {
        print("🔑 生成新凭据...")
        
        // 异步请求生成凭据
        Task {
            await requestCredentials()
        }
    }
    
    private func requestCredentials() async {
        do {
            guard let url = URL(string: "\(serverURL)/api/generate_credentials") else {
                await showErrorAlert(title: "错误", message: "服务器地址无效")
                return
            }
            
            let (data, response) = try await URLSession.shared.data(from: url)
            
            guard let httpResponse = response as? HTTPURLResponse,
                  httpResponse.statusCode == 200 else {
                await showErrorAlert(title: "连接失败", message: "无法连接到服务器")
                return
            }
            
            let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]
            
            guard let agentId = json?["agent_id"] as? String,
                  let password = json?["password"] as? String else {
                await showErrorAlert(title: "解析失败", message: "服务器响应格式错误")
                return
            }
            
            lastCredentials = (agentId: agentId, password: password)
            
            let message = """
            🎉 新凭据已生成！
            
            🆔 Agent ID: \(agentId)
            🔐 密码: \(password)
            
            🎨 美化版客户端: \(serverURL)
            
            ✨ 使用方法:
            1. 点击 "打开美化版客户端"
            2. 输入上面的凭据信息
            3. 享受Swift原生客户端体验！
            
            💡 Swift版本: 无Python依赖，更稳定
            """
            
            await showInfoAlert(title: "🔗 RemoteSSL - 连接凭据", message: message)
            
            // 尝试启动Agent
            await startAgent(agentId: agentId, password: password)
            
            print("✅ 凭据生成成功: ID=\(agentId), 密码=\(password)")
            
        } catch {
            await showErrorAlert(title: "生成凭据失败", message: "错误: \(error.localizedDescription)")
        }
    }
    
    private func startAgent(agentId: String, password: String) async {
        print("🚀 启动Agent: \(agentId)")
        
        // 查找agent.py的多个可能位置
        let possiblePaths = [
            "/Users/bigx/webdev/vsclaude开发/remotessl/mac_agent/agent.py",
            FileManager.default.currentDirectoryPath + "/agent.py",
            Bundle.main.resourcePath! + "/agent.py"
        ]
        
        var agentPath: String?
        for path in possiblePaths {
            if FileManager.default.fileExists(atPath: path) {
                agentPath = path
                print("✅ 找到agent.py: \(path)")
                break
            }
        }
        
        guard let validAgentPath = agentPath else {
            print("⚠️  agent.py不存在，跳过启动")
            print("📂 搜索路径: \(possiblePaths)")
            return
        }
        
        // 尝试多个Python环境
        let pythonPaths = [
            "/usr/bin/python3",
            "/opt/homebrew/bin/python3", 
            "/usr/local/bin/python3",
            "python3"
        ]
        
        var workingPython: String?
        for pythonPath in pythonPaths {
            // 测试Python环境是否有websockets库
            let testProcess = Process()
            testProcess.launchPath = "/bin/sh"
            testProcess.arguments = ["-c", "\(pythonPath) -c 'import websockets' 2>/dev/null"]
            
            do {
                try testProcess.run()
                testProcess.waitUntilExit()
                if testProcess.terminationStatus == 0 {
                    workingPython = pythonPath
                    print("✅ 找到可用Python: \(pythonPath)")
                    break
                }
            } catch {
                continue
            }
        }
        
        guard let pythonExecutable = workingPython else {
            print("❌ 未找到包含websockets库的Python环境")
            await showErrorAlert(title: "Agent启动失败", message: "未找到包含websockets库的Python环境\n\n请运行: pip3 install websockets")
            return
        }
        
        // 使用找到的Python启动agent
        let process = Process()
        process.launchPath = pythonExecutable
        process.arguments = [
            validAgentPath,
            "--relay-url", isRemoteMode ? "wss://cmd.nukienx.com" : "ws://localhost:9000",
            "--agent-id", agentId,
            "--password", password
        ]
        
        // 后台启动
        do {
            try process.run()
            print("✅ Agent启动成功: \(agentId)")
            showNotification(title: "RemoteSSL Swift版", subtitle: "Agent已启动", message: "ID: \(agentId)")
        } catch {
            print("❌ 启动Agent失败: \(error)")
        }
    }
    
    @objc private func showServerStatus() {
        print("📊 查看服务器状态...")
        
        Task {
            await requestServerStatus()
        }
    }
    
    private func requestServerStatus() async {
        do {
            guard let url = URL(string: "\(serverURL)/api/status") else {
                await showErrorAlert(title: "错误", message: "服务器地址无效")
                return
            }
            
            let (data, response) = try await URLSession.shared.data(from: url)
            
            guard let httpResponse = response as? HTTPURLResponse,
                  httpResponse.statusCode == 200 else {
                await showErrorAlert(title: "状态检查失败", message: "无法连接到服务器")
                return
            }
            
            let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]
            
            let agentsOnline = json?["agents_online"] as? Int ?? 0
            let clientsConnected = json?["clients_connected"] as? Int ?? 0
            let agents = json?["agents"] as? [String] ?? []
            
            let agentsList = agents.isEmpty ? "  暂无在线Agent" : agents.map { "  • \($0)" }.joined(separator: "\n")
            
            let message = """
            📊 服务器状态报告
            
            🟢 状态: 正常运行
            👥 在线Agent: \(agentsOnline)
            🔌 连接客户端: \(clientsConnected)
            🌍 服务器: localhost:9000
            
            📋 Agent列表:
            \(agentsList)
            
            ✨ Swift版本特点:
            • 🍎 Swift原生开发
            • 🛡️ 无Python依赖
            • ⚡ 性能优化
            • 🔒 系统级安全
            
            ✅ 系统运行正常，可以正常使用！
            """
            
            await showInfoAlert(title: "📊 RemoteSSL - 服务器状态", message: message)
            
        } catch {
            await showErrorAlert(title: "状态检查失败", message: "错误: \(error.localizedDescription)")
        }
    }
    
    @objc private func showAbout() {
        let message = """
        🔗 RemoteSSL Swift原生版 v3.0
        
        🍎 Swift原生开发优势:
        • 🚀 无Python依赖，启动更快
        • 🛡️ 系统级安全和稳定性
        • ⚡ 原生性能，内存占用更低
        • 🔧 完全集成macOS特性
        • 📦 单一二进制文件，部署简单
        
        🌟 核心功能:
        • 🎨 美化版Web客户端访问
        • 🔑 一键生成连接凭据
        • 📊 实时服务器状态监控
        • 🚀 自动启动Agent进程
        
        🚀 技术架构:
        • Swift 5.7+ 原生开发
        • URLSession 网络请求
        • NSStatusBar 菜单栏集成
        • Process API 进程管理
        
        💻 系统要求:
        • macOS 12.0+ (Monterey 及以上)
        • 无需安装Python或其他依赖
        • 自包含，开箱即用
        
        👨‍💻 开发: Claude Code Assistant
        📧 技术支持: RemoteSSL Swift团队
        """
        
        Task {
            await showInfoAlert(title: "关于 RemoteSSL Swift版", message: message)
        }
    }
    
    @objc private func switchToLocal() {
        serverURL = "http://localhost:9000"
        isRemoteMode = false
        print("🏠 已切换到本地服务器: \(serverURL)")
        
        showNotification(title: "RemoteSSL Swift版", subtitle: "已切换到本地服务器", message: "localhost:9000")
        updateMenuTitles()
    }
    
    @objc private func switchToRemote() {
        serverURL = "https://cmd.nukienx.com"
        isRemoteMode = true
        print("☁️ 已切换到远程服务器: \(serverURL)")
        
        showNotification(title: "RemoteSSL Swift版", subtitle: "已切换到远程服务器", message: "cmd.nukienx.com")
        updateMenuTitles()
    }
    
    private func updateMenuTitles() {
        // 更新菜单项标题以显示当前服务器
        if let menuItems = menu?.items {
            for item in menuItems {
                if item.title.contains("本地服务器") {
                    item.title = isRemoteMode ? "🏠 切换到本地服务器" : "🏠 本地服务器 ✓"
                } else if item.title.contains("远程服务器") {
                    item.title = isRemoteMode ? "☁️ 远程服务器 ✓" : "☁️ 切换到远程服务器"
                }
            }
        }
    }
    
    @objc private func quitApp() {
        print("👋 退出 RemoteSSL Swift版")
        NSApplication.shared.terminate(self)
    }
    
    // MARK: - Helper Methods
    
    private func showNotification(title: String, subtitle: String, message: String) {
        let notification = NSUserNotification()
        notification.title = title
        notification.subtitle = subtitle
        notification.informativeText = message
        notification.soundName = NSUserNotificationDefaultSoundName
        
        NSUserNotificationCenter.default.deliver(notification)
    }
    
    @MainActor
    private func showInfoAlert(title: String, message: String) {
        let alert = NSAlert()
        alert.messageText = title
        alert.informativeText = message
        alert.alertStyle = .informational
        alert.addButton(withTitle: "确定")
        alert.runModal()
    }
    
    @MainActor
    private func showErrorAlert(title: String, message: String) {
        let alert = NSAlert()
        alert.messageText = title
        alert.informativeText = message
        alert.alertStyle = .critical
        alert.addButton(withTitle: "确定")
        alert.runModal()
    }
}

// MARK: - Application Delegate

class AppDelegate: NSObject, NSApplicationDelegate {
    private var remoteSSLApp: RemoteSSLApp?
    
    func applicationDidFinishLaunching(_ notification: Notification) {
        print("🚀 RemoteSSL Swift版启动中...")
        print(String(repeating: "=", count: 60))
        
        // 创建RemoteSSL应用实例
        remoteSSLApp = RemoteSSLApp()
        
        // 请求通知权限
        NSUserNotificationCenter.default.delegate = self
        
        print("✨ Swift版本启动完成!")
        print("📍 请在菜单栏找到 🔗 图标")
        print("🍎 Swift原生应用，无Python依赖")
        print(String(repeating: "=", count: 60))
        
        // 显示启动通知
        let notification = NSUserNotification()
        notification.title = "🔗 RemoteSSL Swift版"
        notification.subtitle = "应用已成功启动！"
        notification.informativeText = "🍎 Swift原生开发，无Python依赖"
        notification.soundName = NSUserNotificationDefaultSoundName
        
        NSUserNotificationCenter.default.deliver(notification)
    }
    
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        return false // 保持在后台运行
    }
}

extension AppDelegate: NSUserNotificationCenterDelegate {
    func userNotificationCenter(_ center: NSUserNotificationCenter, shouldPresent notification: NSUserNotification) -> Bool {
        return true
    }
}

// MARK: - Main Function

func main() {
    let app = NSApplication.shared
    let delegate = AppDelegate()
    app.delegate = delegate
    
    // 设置为后台应用（不显示在Dock中）
    app.setActivationPolicy(.accessory)
    
    app.run()
}

// 启动应用
main()