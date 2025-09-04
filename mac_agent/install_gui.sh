#!/bin/bash

echo "🖥️  RemoteSSL Mac GUI Agent 安装脚本"
echo "=================================="

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要安装 Python3"
    echo "请从 https://python.org 下载安装"
    exit 1
fi

# 安装 GUI 依赖
echo "📦 安装 GUI 依赖库..."
pip3 install -r requirements_gui.txt

# 安装基础依赖
echo "📦 安装基础依赖库..."
pip3 install -r ../requirements.txt

# 设置权限
chmod +x gui_agent.py

# 创建启动脚本
echo "📝 创建启动脚本..."
cat > start_gui.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "🚀 启动 RemoteSSL GUI Agent..."
python3 gui_agent.py
EOF

chmod +x start_gui.sh

# 创建应用程序包（可选）
echo "📱 创建应用程序..."
mkdir -p RemoteSSL.app/Contents/MacOS
mkdir -p RemoteSSL.app/Contents/Resources

cat > RemoteSSL.app/Contents/Info.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>RemoteSSL</string>
    <key>CFBundleIdentifier</key>
    <string>com.remotessl.agent</string>
    <key>CFBundleName</key>
    <string>RemoteSSL</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>LSUIElement</key>
    <true/>
</dict>
</plist>
EOF

cat > RemoteSSL.app/Contents/MacOS/RemoteSSL << EOF
#!/bin/bash
cd "\$(dirname "\$0")/../../.."
python3 gui_agent.py
EOF

chmod +x RemoteSSL.app/Contents/MacOS/RemoteSSL

echo ""
echo "🎉 安装完成！"
echo "=============="
echo ""
echo "🚀 启动方式："
echo "   1. 双击运行: ./start_gui.sh"
echo "   2. 命令行: python3 gui_agent.py"
echo "   3. 应用程序: 双击 RemoteSSL.app"
echo ""
echo "📱 使用说明："
echo "   - 启动后在菜单栏找到 🔗 图标"
echo "   - 点击图标查看菜单选项"
echo "   - 首次使用需要配置服务器地址"
echo ""
echo "🔧 功能特性："
echo "   ✅ 菜单栏常驻运行"
echo "   ✅ 一键生成连接凭据"
echo "   ✅ 显示二维码给 iOS 扫描"
echo "   ✅ 自动连接和断开"
echo "   ✅ 连接状态显示"
echo ""