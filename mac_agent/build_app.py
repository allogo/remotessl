#!/usr/bin/env python3
"""
RemoteSSL Mac 客户端打包脚本
创建独立的 .app 应用程序
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

class AppBuilder:
    def __init__(self):
        self.app_name = "RemoteSSL"
        self.bundle_id = "com.remotessl.agent"
        self.version = "1.0"
        self.build_dir = Path("build")
        self.app_dir = self.build_dir / f"{self.app_name}.app"
        
    def clean_build_dir(self):
        """清理构建目录"""
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        self.build_dir.mkdir(exist_ok=True)
        print("✅ 构建目录已清理")
        
    def create_app_structure(self):
        """创建 .app 目录结构"""
        # 创建目录结构
        (self.app_dir / "Contents" / "MacOS").mkdir(parents=True)
        (self.app_dir / "Contents" / "Resources").mkdir(parents=True)
        (self.app_dir / "Contents" / "Frameworks").mkdir(parents=True)
        print("✅ App 目录结构已创建")
        
    def create_info_plist(self):
        """创建 Info.plist"""
        plist_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>{self.app_name}</string>
    <key>CFBundleExecutable</key>
    <string>{self.app_name}</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>{self.bundle_id}</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>{self.app_name}</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{self.version}</string>
    <key>CFBundleVersion</key>
    <string>{self.version}</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>LSUIElement</key>
    <true/>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>NSRequiresAquaSystemAppearance</key>
    <false/>
    <key>LSApplicationCategoryType</key>
    <string>public.app-category.utilities</string>
</dict>
</plist>'''
        
        plist_path = self.app_dir / "Contents" / "Info.plist"
        plist_path.write_text(plist_content)
        print("✅ Info.plist 已创建")
        
    def create_launcher_script(self):
        """创建启动脚本"""
        launcher_content = f'''#!/bin/bash

# RemoteSSL 启动脚本
APP_DIR="$(dirname "$0")/.."
RESOURCES_DIR="$APP_DIR/Contents/Resources"
PYTHON_DIR="$RESOURCES_DIR/python"

# 设置环境变量
export PYTHONPATH="$RESOURCES_DIR:$PYTHONPATH"
export PATH="$PYTHON_DIR/bin:$PATH"

# 切换到资源目录
cd "$RESOURCES_DIR"

# 启动应用
"$PYTHON_DIR/bin/python3" gui_agent.py

# 如果 Python 不在预期位置，尝试系统 Python
if [ $? -ne 0 ]; then
    echo "尝试使用系统 Python..."
    /usr/bin/python3 gui_agent.py
fi
'''
        
        launcher_path = self.app_dir / "Contents" / "MacOS" / self.app_name
        launcher_path.write_text(launcher_content)
        launcher_path.chmod(0o755)
        print("✅ 启动脚本已创建")
        
    def copy_source_files(self):
        """复制源文件"""
        resources_dir = self.app_dir / "Contents" / "Resources"
        
        # 复制 Python 文件
        files_to_copy = [
            "gui_agent.py",
            "agent.py", 
            "requirements.txt",
            "requirements_gui.txt"
        ]
        
        for file in files_to_copy:
            if Path(file).exists():
                shutil.copy2(file, resources_dir)
                print(f"✅ 已复制 {file}")
            else:
                print(f"⚠️  文件不存在: {file}")
                
    def create_run_script(self):
        """创建独立运行脚本"""
        run_script_content = '''#!/bin/bash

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
'''
        
        run_script_path = self.app_dir / "Contents" / "Resources" / "run_standalone.sh"
        run_script_path.write_text(run_script_content)
        run_script_path.chmod(0o755)
        print("✅ 独立运行脚本已创建")
        
    def create_app_icon(self):
        """创建应用图标"""
        # 使用 SF Symbols 或 Emoji 创建简单图标
        try:
            # 创建一个简单的文本图标
            icon_script = '''
import os
from PIL import Image, ImageDraw, ImageFont

# 创建图标
size = 1024
img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# 绘制背景
draw.rounded_rectangle([50, 50, size-50, size-50], 
                      radius=150, fill=(30, 30, 30, 255))

# 绘制终端窗口
window_rect = [200, 250, size-200, size-250]
draw.rounded_rectangle(window_rect, radius=20, fill=(40, 40, 40, 255))

# 绘制标题栏
draw.rounded_rectangle([200, 250, size-200, 320], 
                      radius=20, fill=(60, 60, 60, 255))

# 绘制按钮
colors = [(255, 95, 87), (255, 189, 46), (40, 200, 64)]
for i, color in enumerate(colors):
    x = 230 + i * 40
    draw.ellipse([x, 275, x+20, 295], fill=color)

# 绘制终端文本
try:
    # 尝试使用系统字体
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 40)
except:
    font = None

draw.text((250, 400), "$ ssh remote", fill=(0, 255, 0), font=font)
draw.text((250, 450), "Connected ✓", fill=(0, 255, 0), font=font)

# 保存图标
img.save("AppIcon.png")
print("图标已创建")
'''
            
            # 先检查是否有 Pillow
            try:
                import PIL
                exec(icon_script)
                
                # 移动图标到正确位置
                icon_src = Path("AppIcon.png")
                if icon_src.exists():
                    icon_dst = self.app_dir / "Contents" / "Resources" / "AppIcon.png"
                    shutil.move(icon_src, icon_dst)
                    print("✅ 应用图标已创建")
                else:
                    print("⚠️  图标创建失败，将使用默认图标")
            except ImportError:
                print("⚠️  PIL 库未安装，跳过图标创建")
                
        except Exception as e:
            print(f"⚠️  创建图标时出错: {e}")
            
    def create_installer_script(self):
        """创建安装脚本"""
        installer_content = f'''#!/bin/bash

echo "📱 RemoteSSL Mac 客户端安装器"
echo "==========================="

# 获取安装位置
APP_NAME="{self.app_name}.app"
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
'''
        
        installer_path = Path("install_remotessl.sh")
        installer_path.write_text(installer_content)
        installer_path.chmod(0o755)
        print("✅ 安装脚本已创建")
        
    def build(self):
        """构建应用程序"""
        print("🔨 开始构建 RemoteSSL Mac 客户端...")
        print("=" * 50)
        
        self.clean_build_dir()
        self.create_app_structure()
        self.create_info_plist()
        self.create_launcher_script()
        self.copy_source_files()
        self.create_run_script()
        self.create_app_icon()
        self.create_installer_script()
        
        print("=" * 50)
        print("🎉 构建完成！")
        print("")
        print("📁 构建产物:")
        print(f"   - {self.app_name}.app: build/{self.app_name}.app")
        print(f"   - 安装脚本: install_remotessl.sh")
        print("")
        print("🚀 安装方法:")
        print("   ./install_remotessl.sh")
        print("")
        print("💡 手动安装:")
        print(f"   拖拽 build/{self.app_name}.app 到 应用程序 文件夹")
        print("")

if __name__ == "__main__":
    builder = AppBuilder()
    builder.build()