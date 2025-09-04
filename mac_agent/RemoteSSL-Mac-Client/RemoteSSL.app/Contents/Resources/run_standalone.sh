#!/bin/bash

# RemoteSSL 独立运行脚本
echo "🚀 启动 RemoteSSL Mac 客户端..."

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要安装 Python3"
    echo "请从 https://python.org 下载安装"
    exit 1
fi

# 获取脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查并安装依赖
if [ ! -f ".deps_installed" ]; then
    echo "📦 首次运行，安装依赖..."
    pip3 install -r requirements_gui.txt
    touch .deps_installed
    echo "✅ 依赖安装完成"
fi

# 启动 GUI
echo "🖥️  启动图形界面..."
python3 gui_agent.py
