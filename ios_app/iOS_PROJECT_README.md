# 📱 Annic iOS 应用

## 🚀 项目概述

Annic iOS 应用是一个完整的原生 iOS 客户端，使用 SwiftUI 构建，提供专业的远程终端访问体验。

## ✨ 功能特性

### 核心功能
- 🔐 **用户认证** - 完整的登录注册系统
- 💻 **远程终端** - 实时终端连接和操作
- 📷 **二维码扫描** - 快速连接到远程服务器
- 📊 **使用统计** - 详细的使用数据和分析
- ⚙️ **设置管理** - 个性化配置选项

### 技术特性
- 📱 原生 SwiftUI 界面
- 🔄 WebSocket 实时连接
- 🎨 现代化设计语言
- 📈 Charts 框架集成
- 🔒 生物识别登录支持

## 🛠️ 开发环境

### 系统要求
- macOS 13.0+ (Ventura)
- Xcode 15.0+
- iOS 15.0+ 部署目标
- Swift 5.9+

### 依赖框架
- **SwiftUI** - 用户界面框架
- **Combine** - 响应式编程
- **Charts** - 数据可视化 (iOS 16+)
- **AVFoundation** - 二维码扫描

## 🚀 快速开始

### 1. 打开项目
```bash
# 在 Finder 中打开项目
open ios_app/Annic.xcodeproj

# 或使用命令行
xed ios_app/
```

### 2. 配置开发团队
1. 在 Xcode 中选择项目
2. 选择 "Annic" target
3. 在 "Signing & Capabilities" 中设置开发团队

### 3. 运行项目
- 选择模拟器或真机设备
- 点击运行按钮 (⌘+R)

## 📁 项目结构

```
Annic/
├── 📄 AnnicApp.swift          # 应用入口点
├── 📄 ContentView.swift       # 主视图和认证
├── 📄 DashboardView.swift     # 用户仪表板
├── 📄 TerminalView.swift      # 终端界面
├── 📄 SettingsView.swift      # 设置页面
├── 📄 QRCodeScannerView.swift # 二维码扫描
├── 📄 Info.plist             # 应用配置
├── 📁 Assets.xcassets/        # 图片和颜色资源
│   ├── 📁 AppIcon.appiconset/ # 应用图标
│   └── 📁 AccentColor.colorset/ # 主题色
└── 📁 Preview Content/        # SwiftUI 预览资源
```

## 🎨 界面设计

### 设计系统
- **主色调**: 渐变蓝紫色 (#667eea → #764ba2)
- **字体**: SF Pro Display / SF Mono
- **图标**: SF Symbols 系统图标
- **布局**: 卡片式设计，毛玻璃效果

### 页面结构
1. **认证页面** - 登录/注册界面
2. **仪表板** - 用户信息和使用统计
3. **终端页面** - 远程终端连接和操作
4. **设置页面** - 应用配置和用户管理

## 🔧 配置选项

### 网络配置
```swift
// 修改 API 基础地址
private let baseURL = "https://your-api-domain.com/web_system/api"
```

### 应用配置
- **Bundle ID**: com.annic.app
- **版本**: 2.0
- **最低支持**: iOS 15.0
- **设备**: iPhone (可扩展到 iPad)

## 📷 二维码功能

### 相机权限
应用需要相机权限来扫描二维码，权限描述：
```
用于扫描二维码快速连接到远程服务器
```

### 二维码格式
```
annic://connect?server=ws://example.com:9000&agent=12345&password=abcdef
```

## 🔐 安全特性

### 数据安全
- 本地密码加密存储
- WebSocket 安全连接 (WSS)
- 生物识别认证支持
- 自动会话超时

### 权限管理
- 相机访问权限
- 网络访问权限
- 推送通知权限 (可选)

## 🚀 构建和发布

### 开发构建
```bash
# 使用 Xcode 构建
⌘+B

# 或使用命令行
xcodebuild -project Annic.xcodeproj -scheme Annic -destination 'platform=iOS Simulator,name=iPhone 15'
```

### 发布准备
1. 更新版本号
2. 配置发布证书
3. 创建 App Store Connect 记录
4. 提交审核

## 🛠️ 开发指南

### 添加新功能
1. 创建新的 SwiftUI View
2. 在对应的 ViewModel 中添加逻辑
3. 更新导航结构
4. 添加必要的测试

### 调试技巧
- 使用 SwiftUI Previews 快速预览
- Console 应用查看设备日志
- Xcode Instruments 性能分析
- 网络请求调试

## 📋 待办事项

### 短期优化
- [ ] 添加 Push Notifications
- [ ] 实现离线模式
- [ ] 优化网络错误处理
- [ ] 添加更多主题选项

### 长期规划
- [ ] iPad 适配
- [ ] Apple Watch 支持
- [ ] Siri Shortcuts 集成
- [ ] Widget 扩展

## 🐛 问题排查

### 常见问题

**Q: 编译错误 "Cannot find 'Charts' in scope"**  
A: Charts 框架需要 iOS 16+，在 iOS 15 设备上会自动使用替代方案

**Q: 二维码扫描不工作**  
A: 检查相机权限，确保在真机上测试（模拟器不支持相机）

**Q: WebSocket 连接失败**  
A: 确保服务器地址正确，检查网络连接

**Q: 登录状态丢失**  
A: 检查 UserDefaults 存储，可能需要重新实现持久化

## 📞 技术支持

- **项目文档**: 查看根目录 README.md
- **API 文档**: web_system/api/ 目录
- **问题反馈**: GitHub Issues
- **技术讨论**: 项目 Wiki

---

## 🎉 开始开发

现在您可以直接在 Xcode 中打开 `Annic.xcodeproj` 文件开始开发了！

1. 双击 `ios_app/Annic.xcodeproj` 文件
2. 等待 Xcode 加载项目
3. 选择模拟器或设备
4. 点击运行按钮

**🚀 祝开发愉快！**