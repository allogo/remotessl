#!/bin/bash

echo "📱 RemoteSSL Mac 客户端安装器"
echo "==========================="

# 获取安装位置
APP_NAME="RemoteSSL-Cloud.app"
INSTALL_DIR="/Applications"
BUILD_DIR="$(dirname "$0")/build"

if [ ! -d "$BUILD_DIR/$APP_NAME" ]; then
    echo "❌ 找不到应用包: $BUILD_DIR/$APP_NAME"
    exit 1
fi

echo "📁 准备安装到: $INSTALL_DIR/$APP_NAME"

# 检查权限
if [ ! -w "$INSTALL_DIR" ]; then
    echo "🔐 需要管理员权限..."
    sudo cp -R "$BUILD_DIR/$APP_NAME" "$INSTALL_DIR/"
    sudo chown -R $(whoami):staff "$INSTALL_DIR/$APP_NAME"
else
    cp -R "$BUILD_DIR/$APP_NAME" "$INSTALL_DIR/"
fi

if [ -d "$INSTALL_DIR/$APP_NAME" ]; then
    echo "✅ 安装成功！"
    echo ""
    echo "🚀 启动方法："
    echo "   1. 在启动台找到 RemoteSSL"
    echo "   2. 或在应用程序文件夹双击"
    echo "   3. 首次启动需要在菜单栏找到 🔗 图标"
    echo ""
    echo "📋 使用步骤："
    echo "   1. 点击菜单栏 🔗 图标"
    echo "   2. 配置服务器: wss://cmd.nukienx.com"  
    echo "   3. 生成凭据并连接"
    echo ""
    
    # 询问是否立即启动
    read -p "是否现在启动 RemoteSSL? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        open "$INSTALL_DIR/$APP_NAME"
    fi
else
    echo "❌ 安装失败"
    exit 1
fi
