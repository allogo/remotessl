# RemoteSSL iOS App

RemoteSSL 的 iOS 客户端应用，支持连接到远程 Mac 终端。

## 功能特性

- 🔗 WebSocket 连接到 Relay 服务器
- 📱 原生 iOS 终端界面
- 📷 二维码扫描连接
- ⌨️ 完整的终端按键支持
- 🔧 Ctrl、Alt、方向键等特殊键
- 📐 自动终端大小调整

## 系统要求

- iOS 17.0+
- Xcode 15.0+
- Swift 5.9+

## 安装步骤

1. 用 Xcode 打开 `RemoteSSL.xcodeproj`
2. 选择你的开发团队和证书
3. 连接 iPhone 或使用模拟器
4. 点击运行（⌘+R）

## 使用方法

### 1. 手动连接
- 输入 Relay 服务器地址（如 `ws://your-server.com:8000`）
- 输入 Agent ID 和密码
- 点击"连接"

### 2. 二维码连接
- 点击"扫码连接"
- 扫描 Mac Agent 生成的二维码
- 自动填入连接信息并连接

### 3. 终端操作
- 支持所有标准终端操作
- 使用底部工具栏输入特殊键
- 支持 Ctrl+C、Ctrl+Z 等组合键

## 权限说明

应用需要以下权限：
- 📷 相机权限：用于扫描二维码
- 🌐 网络权限：连接到 Relay 服务器

## 技术架构

```
┌─────────────────┐
│   ContentView   │  ← 主界面和连接管理
└─────────────────┘
         │
┌─────────────────┐
│ WebSocketManager│  ← WebSocket 连接管理
└─────────────────┘
         │
┌─────────────────┐
│  TerminalView   │  ← 终端 UI 和输入处理
└─────────────────┘
```

## 开发说明

### 主要文件
- `RemoteSSLApp.swift`: App 入口点
- `ContentView.swift`: 主界面和连接逻辑
- `WebSocketManager.swift`: WebSocket 连接管理
- `TerminalView.swift`: 终端 UI 实现

### 扩展建议
- [ ] 添加连接历史记录
- [ ] 支持多标签页终端
- [ ] 添加主题颜色设置
- [ ] 文件传输功能
- [ ] TouchID/FaceID 认证

## 故障排除

### 连接问题
1. 检查 Relay 服务器是否运行
2. 确认网络连接正常
3. 验证 Agent ID 和密码正确

### 终端问题
1. 检查特殊字符显示
2. 调整字体大小设置
3. 重启应用重新连接

## 许可协议

MIT License - 详见 LICENSE 文件