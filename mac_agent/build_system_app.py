#!/usr/bin/env python3
"""
构建RemoteSSL系统兼容版Mac客户端
使用系统自带Python，提高兼容性和稳定性
"""

import os
import shutil
import subprocess
from pathlib import Path

class SystemCompatibleAppBuilder:
    def __init__(self):
        self.app_name = "RemoteSSL-System"
        self.bundle_id = "com.remotessl.system"
        self.build_dir = Path("build")
        self.app_dir = self.build_dir / f"{self.app_name}.app"
        
    def clean_build(self):
        """清理构建目录"""
        print("🧹 清理构建目录...")
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        self.build_dir.mkdir()
        print("✅ 构建目录清理完成")
        
    def create_app_structure(self):
        """创建应用结构"""
        print("📁 创建系统兼容版应用结构...")
        
        directories = [
            self.app_dir / "Contents",
            self.app_dir / "Contents" / "MacOS", 
            self.app_dir / "Contents" / "Resources",
            self.app_dir / "Contents" / "Frameworks"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        print("✅ 系统兼容版应用结构创建完成")
        
    def create_info_plist(self):
        """创建系统兼容版Info.plist"""
        print("📄 创建系统兼容版Info.plist...")
        
        info_plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh-CN</string>
    <key>CFBundleDisplayName</key>
    <string>{self.app_name}</string>
    <key>CFBundleExecutable</key>
    <string>{self.app_name}</string>
    <key>CFBundleIdentifier</key>
    <string>{self.bundle_id}</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>{self.app_name}</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>2.0</string>
    <key>CFBundleVersion</key>
    <string>2.0-system</string>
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
    <key>CFBundleDocumentTypes</key>
    <array/>
    <key>NSHumanReadableCopyright</key>
    <string>© 2024 RemoteSSL System Compatible. Powered by Claude Code.</string>
</dict>
</plist>"""
        
        info_plist_path = self.app_dir / "Contents" / "Info.plist"
        info_plist_path.write_text(info_plist_content)
        
        print("✅ 系统兼容版Info.plist创建完成")
        
    def create_launcher(self):
        """创建系统兼容版启动器"""
        print("🚀 创建系统兼容版启动器...")
        
        launcher_content = f"""#!/bin/bash
# RemoteSSL 系统兼容版启动器
# 优先使用macOS系统自带Python

echo "🚀 RemoteSSL 系统兼容版启动中..."
echo "🛡️ 优先使用系统自带Python提高兼容性"

# 获取应用目录
APP_DIR="$(dirname "$0")/.."
RESOURCES_DIR="$APP_DIR/Contents/Resources"

# 切换到资源目录
cd "$RESOURCES_DIR"

echo "📁 资源目录: $RESOURCES_DIR"

# 检查系统Python
check_python() {{
    local python_cmd="$1"
    echo "🔍 检查 $python_cmd..."
    
    if command -v "$python_cmd" &> /dev/null; then
        local version=$("$python_cmd" --version 2>&1)
        echo "✅ 找到: $version"
        
        # 检查版本是否满足要求 (3.7+)
        local major=$("$python_cmd" -c "import sys; print(sys.version_info.major)" 2>/dev/null)
        local minor=$("$python_cmd" -c "import sys; print(sys.version_info.minor)" 2>/dev/null)
        
        if [ "$major" = "3" ] && [ "$minor" -ge "7" ]; then
            echo "✅ 版本满足要求: Python $major.$minor"
            return 0
        else
            echo "❌ 版本不满足要求: Python $major.$minor (需要3.7+)"
            return 1
        fi
    else
        echo "❌ 未找到 $python_cmd"
        return 1
    fi
}}

# 安装依赖的函数
install_deps() {{
    local python_cmd="$1"
    echo "📦 检查并安装依赖..."
    
    # 检查是否需要安装依赖
    local missing_deps=()
    
    if ! "$python_cmd" -c "import rumps" 2>/dev/null; then
        missing_deps+=("rumps")
    fi
    
    if ! "$python_cmd" -c "import requests" 2>/dev/null; then
        missing_deps+=("requests")
    fi
    
    if [ ${{#missing_deps[@]}} -eq 0 ]; then
        echo "✅ 所有依赖已安装"
        return 0
    fi
    
    echo "⚠️  缺少依赖: ${{missing_deps[@]}}"
    echo "🔧 正在安装依赖..."
    
    # 尝试安装依赖
    for dep in "${{missing_deps[@]}}"; do
        echo "安装 $dep..."
        if "$python_cmd" -m pip install --user "$dep" --quiet; then
            echo "✅ $dep 安装成功"
        else
            echo "❌ $dep 安装失败"
            return 1
        fi
    done
    
    return 0
}}

# 启动应用的函数
launch_app() {{
    local python_cmd="$1"
    echo "🐍 使用 $python_cmd 启动RemoteSSL系统兼容版..."
    
    # 安装依赖
    if ! install_deps "$python_cmd"; then
        echo "❌ 依赖安装失败"
        return 1
    fi
    
    # 启动应用
    "$python_cmd" system_compatible_app.py
    return $?
}}

# 按优先级尝试不同的Python版本
echo "🔍 寻找合适的Python环境..."

# 1. 优先使用系统自带Python 3
if check_python "/usr/bin/python3"; then
    if launch_app "/usr/bin/python3"; then
        echo "✅ 系统兼容版启动成功"
        exit 0
    fi
fi

# 2. 尝试系统路径中的python3
if check_python "python3"; then
    if launch_app "python3"; then
        echo "✅ 系统兼容版启动成功"
        exit 0
    fi
fi

# 3. 尝试Homebrew Python (如果有)
if check_python "/opt/homebrew/bin/python3"; then
    if launch_app "/opt/homebrew/bin/python3"; then
        echo "✅ 系统兼容版启动成功"
        exit 0
    fi
fi

# 4. 尝试其他可能的Python路径
for python_path in "/usr/local/bin/python3" "/Library/Frameworks/Python.framework/Versions/3.9/bin/python3"; do
    if check_python "$python_path"; then
        if launch_app "$python_path"; then
            echo "✅ 系统兼容版启动成功"
            exit 0
        fi
    fi
done

# 如果所有尝试都失败了
echo "❌ 无法找到合适的Python环境或启动失败"
echo ""
echo "🛠️ 解决方案:"
echo "1. 确保已安装Python 3.7+"
echo "2. 运行以下命令安装依赖:"
echo "   /usr/bin/python3 -m pip install --user rumps requests"
echo "3. 或者安装Homebrew并运行:"
echo "   brew install python"
echo "   pip3 install rumps requests"

# 显示用户友好的错误对话框
osascript -e 'display dialog "RemoteSSL 系统兼容版启动失败\\n\\n可能的原因：\\n• Python依赖缺失\\n• Python版本过低\\n\\n解决方案：\\n1. 打开终端\\n2. 运行: /usr/bin/python3 -m pip install --user rumps requests\\n3. 重新启动应用\\n\\n如仍有问题，请联系技术支持" buttons {{"确定"}} default button "确定" with title "RemoteSSL 系统兼容版" with icon caution'

exit 1
"""
        
        launcher_path = self.app_dir / "Contents" / "MacOS" / self.app_name
        launcher_path.write_text(launcher_content)
        launcher_path.chmod(0o755)
        
        print("✅ 系统兼容版启动器创建完成")
        
    def copy_source_files(self):
        """复制系统兼容版源文件"""
        print("📦 复制系统兼容版源文件...")
        
        resources_dir = self.app_dir / "Contents" / "Resources"
        
        # 复制系统兼容版应用主文件
        if Path("system_compatible_app.py").exists():
            shutil.copy2("system_compatible_app.py", resources_dir)
            print("✅ 已复制系统兼容版主程序")
        else:
            print("❌ system_compatible_app.py 不存在")
            return False
        
        # 复制agent文件
        if Path("agent.py").exists():
            shutil.copy2("agent.py", resources_dir)
            print("✅ 已复制agent程序")
        
        # 创建系统兼容版README
        readme_content = """🔗 RemoteSSL 系统兼容版 v2.0

🛡️ 兼容性优先，稳定可靠！

🌟 兼容性特点:
• 优先使用macOS系统自带Python
• 简化功能设计，提高稳定性
• 自动依赖检测和安装
• 完善的错误处理和用户提示

🚀 使用方法:
1. 双击启动应用
2. 在菜单栏找到 🔗 图标
3. 点击 "生成新凭据" 获取连接信息
4. 点击 "打开美化版客户端" 访问终端

📦 系统要求:
- macOS 10.15+ (Catalina 及以上)
- Python 3.7+ (系统通常自带)
- 网络连接

🔧 依赖管理:
应用会自动检测和安装所需依赖:
- rumps (菜单栏应用支持)
- requests (HTTP 请求)

如需手动安装依赖:
/usr/bin/python3 -m pip install --user rumps requests

🛠️ 故障排除:
1. 如果应用启动失败，请打开终端运行:
   /usr/bin/python3 -m pip install --user rumps requests

2. 如果仍有问题，检查Python版本:
   /usr/bin/python3 --version

3. 确保Python版本为3.7或更高

💡 设计理念:
• 兼容性优先于功能丰富度
• 使用系统资源，减少外部依赖
• 自动化处理，降低用户使用门槛
• 稳定运行，减少崩溃和错误

📧 技术支持: RemoteSSL 系统兼容版团队
🌐 项目主页: https://github.com/remotessl/system
"""
        
        readme_path = resources_dir / "README.txt"
        readme_path.write_text(readme_content, encoding='utf-8')
        print("✅ 系统兼容版README创建完成")
        
        # 创建依赖说明文件
        requirements_content = """# RemoteSSL 系统兼容版依赖

## 核心依赖
rumps>=0.3.0      # macOS菜单栏应用框架
requests>=2.25.0  # HTTP客户端库

## 安装方法
# 使用系统Python安装 (推荐)
/usr/bin/python3 -m pip install --user rumps requests

# 或使用Homebrew Python
pip3 install rumps requests

## 版本要求
- Python 3.7+
- macOS 10.15+

## 说明
系统兼容版专为稳定性设计，只包含必要的核心依赖。
应用启动时会自动检测并安装缺失的依赖。
"""
        
        requirements_path = resources_dir / "requirements_system.txt"
        requirements_path.write_text(requirements_content)
        print("✅ 系统兼容版依赖说明创建完成")
        
        return True
        
    def create_system_dmg(self):
        """创建系统兼容版DMG安装包"""
        print("📦 创建系统兼容版DMG安装包...")
        
        dmg_dir = self.build_dir / "dmg"
        if dmg_dir.exists():
            shutil.rmtree(dmg_dir)
        dmg_dir.mkdir()
        
        # 复制应用到DMG目录
        shutil.copytree(self.app_dir, dmg_dir / f"{self.app_name}.app")
        
        # 创建应用程序快捷方式
        applications_link = dmg_dir / "Applications"
        if not applications_link.exists():
            os.symlink("/Applications", applications_link)
            
        # 创建系统兼容版安装说明
        install_guide = """🔗 RemoteSSL 系统兼容版安装指南

🛡️ 专为系统兼容性设计！

📥 快速安装:
1. 拖拽 RemoteSSL-System.app 到 Applications 文件夹
2. 在启动台找到 "RemoteSSL-System" 并启动
3. 在菜单栏找到 🔗 图标

🛡️ 兼容性优势:
✅ 使用macOS系统自带Python
✅ 自动检测和安装依赖
✅ 简化功能，提高稳定性
✅ 完善的错误处理机制
✅ 用户友好的提示信息

🚀 首次使用:
1. 点击 🔗 → "生成新凭据"
2. 点击 🔗 → "打开美化版客户端"
3. 在网页输入生成的凭据
4. 享受稳定的远程终端体验！

🔧 自动依赖管理:
应用会自动检测并安装所需依赖:
• rumps (菜单栏应用支持)
• requests (网络请求)

⚠️ 如遇启动问题:
1. 确保macOS版本为10.15+
2. 打开终端运行以下命令:
   /usr/bin/python3 -m pip install --user rumps requests
3. 重新启动应用

🌟 系统兼容版特点:
• 🐍 优先使用系统Python，兼容性最佳
• 🛠️ 自动依赖管理，无需手动配置
• 🛡️ 稳定性优先，减少崩溃和错误
• 💡 智能错误提示，问题解决更容易
• ⚡ 快速启动，低资源占用

📱 功能完整:
• 生成连接凭据
• 启动Agent进程
• 服务器状态监控
• 美化版Web客户端
• 完整的设置选项

🎯 适用场景:
• 系统环境复杂的用户
• 追求稳定性的用户
• Python环境配置困难的用户
• 企业和教育机构部署

🎊 享受最稳定的RemoteSSL体验！
"""
        
        guide_path = dmg_dir / "安装说明.txt"
        guide_path.write_text(install_guide, encoding='utf-8')
        
        # 创建故障排除指南
        troubleshooting_content = """🛠️ RemoteSSL 系统兼容版故障排除指南

❓ 应用无法启动？
解决方案：
1. 打开终端 (Applications > Utilities > Terminal)
2. 运行: /usr/bin/python3 --version
3. 确保版本为Python 3.7或更高
4. 运行: /usr/bin/python3 -m pip install --user rumps requests
5. 重新启动应用

❓ 显示"Python环境未找到"？
解决方案：
1. 检查系统Python: /usr/bin/python3 --version
2. 如果没有Python，请更新macOS到最新版本
3. 或安装Homebrew: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
4. 然后安装Python: brew install python

❓ 依赖安装失败？
解决方案：
1. 确保网络连接正常
2. 尝试手动安装: /usr/bin/python3 -m pip install --user --upgrade pip
3. 然后安装依赖: /usr/bin/python3 -m pip install --user rumps requests
4. 检查安装: /usr/bin/python3 -c "import rumps, requests; print('依赖OK')"

❓ 菜单栏图标不显示？
解决方案：
1. 检查系统偏好设置 > 通知 > RemoteSSL-System
2. 允许通知和显示在菜单栏
3. 重启应用
4. 检查菜单栏是否太挤，尝试关闭其他应用

❓ 无法连接到服务器？
解决方案：
1. 确保服务器正在运行 (http://localhost:9000)
2. 检查防火墙设置
3. 尝试重新启动服务器
4. 检查网络连接

❓ 生成凭据失败？
解决方案：
1. 检查网络连接
2. 确认服务器地址正确
3. 检查服务器状态
4. 尝试重启应用和服务器

📞 联系技术支持:
如果以上方案都无法解决问题，请联系技术支持并提供：
1. macOS版本
2. Python版本 (/usr/bin/python3 --version)
3. 错误信息截图
4. 应用日志 (在终端中启动应用可看到详细日志)

💡 预防措施:
• 定期更新macOS到最新版本
• 保持网络连接稳定
• 不要删除或移动系统Python
• 定期清理系统缓存

🚀 获得最佳体验:
• 使用有线网络连接
• 关闭不必要的VPN软件
• 确保足够的系统资源
• 定期重启应用释放内存
"""
        
        troubleshooting_path = dmg_dir / "故障排除.txt"
        troubleshooting_path.write_text(troubleshooting_content, encoding='utf-8')
        
        # 创建DMG
        dmg_path = f"{self.app_name}-v2.0-Compatible.dmg"
        
        try:
            if Path(dmg_path).exists():
                os.remove(dmg_path)
                
            cmd = [
                "hdiutil", "create",
                "-volname", f"{self.app_name} v2.0 兼容版",
                "-srcfolder", str(dmg_dir),
                "-ov",
                "-format", "UDZO",
                dmg_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                size = Path(dmg_path).stat().st_size / 1024 / 1024
                print(f"✅ 系统兼容版DMG创建成功: {dmg_path} ({size:.1f} MB)")
                return True
            else:
                print(f"❌ DMG创建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 创建DMG时出错: {e}")
            return False
    
    def build(self):
        """执行系统兼容版完整构建"""
        print("🚀 RemoteSSL 系统兼容版构建开始")
        print("=" * 70)
        
        try:
            self.clean_build()
            self.create_app_structure()
            self.create_info_plist()  
            self.create_launcher()
            
            if not self.copy_source_files():
                return False
                
            print("✅ 系统兼容版应用构建完成!")
            
            # 创建DMG
            if shutil.which('hdiutil'):
                self.create_system_dmg()
            else:
                print("ℹ️  跳过DMG创建 (需要macOS)")
                
            print("\\n🎉 系统兼容版构建完成!")
            print("=" * 70)
            print(f"📁 应用位置: {self.app_dir}")
            
            if Path(f"{self.app_name}-v2.0-Compatible.dmg").exists():
                print(f"💾 安装包: {self.app_name}-v2.0-Compatible.dmg")
                
            print("\\n🧪 测试方法:")
            print(f"   open {self.app_dir}")
            print("   或安装DMG到应用程序文件夹")
            
            print("\\n🛡️ 兼容性特色:")
            print("   • 系统Python优先")
            print("   • 自动依赖管理")
            print("   • 稳定性优先设计")
            print("   • 完善错误处理")
            
            return True
            
        except Exception as e:
            print(f"❌ 系统兼容版构建失败: {e}")
            return False

def main():
    """主函数"""
    builder = SystemCompatibleAppBuilder()
    success = builder.build()
    
    if success:
        print("\\n✨ RemoteSSL 系统兼容版构建成功！")
        print("🛡️ 专为兼容性和稳定性设计")
        print("🐍 优先使用macOS系统自带Python")
        print("🔧 自动依赖检测和安装")
        print("💡 用户友好的错误处理和提示")
    else:
        print("\\n💥 系统兼容版构建失败，请检查错误信息")
        
    return success

if __name__ == "__main__":
    main()