#!/usr/bin/env python3
"""
构建RemoteSSL美化版Mac客户端
包含所有新功能和美化界面适配
"""

import os
import shutil
import subprocess
from pathlib import Path

class BeautifulAppBuilder:
    def __init__(self):
        self.app_name = "RemoteSSL-Beautiful"
        self.bundle_id = "com.remotessl.beautiful"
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
        print("📁 创建美化版应用结构...")
        
        directories = [
            self.app_dir / "Contents",
            self.app_dir / "Contents" / "MacOS", 
            self.app_dir / "Contents" / "Resources",
            self.app_dir / "Contents" / "Frameworks"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        print("✅ 美化版应用结构创建完成")
        
    def create_info_plist(self):
        """创建美化版Info.plist"""
        print("📄 创建美化版Info.plist...")
        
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
    <string>2.0</string>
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
    <string>© 2024 RemoteSSL Beautiful. Powered by Claude Code.</string>
</dict>
</plist>"""
        
        info_plist_path = self.app_dir / "Contents" / "Info.plist"
        info_plist_path.write_text(info_plist_content)
        
        print("✅ 美化版Info.plist创建完成")
        
    def create_launcher(self):
        """创建美化版启动器"""
        print("🚀 创建美化版启动器...")
        
        launcher_content = f"""#!/bin/bash
# RemoteSSL 美化版启动器

echo "🚀 RemoteSSL 美化版启动中..."

# 获取应用目录
APP_DIR="$(dirname "$0")/.."
RESOURCES_DIR="$APP_DIR/Contents/Resources"

# 设置环境
export PYTHONPATH="$RESOURCES_DIR:$PYTHONPATH"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"

# 切换到资源目录
cd "$RESOURCES_DIR"

# 显示启动信息
echo "📁 资源目录: $RESOURCES_DIR"
echo "🎨 美化版RemoteSSL启动中..."

# 检查依赖
check_dependency() {{
    python3 -c "import $1" 2>/dev/null
    return $?
}}

echo "🔍 检查依赖库..."
missing_deps=()

if ! check_dependency "rumps"; then
    missing_deps+=("rumps")
fi

if ! check_dependency "requests"; then
    missing_deps+=("requests")
fi

if ! check_dependency "qrcode"; then
    missing_deps+=("qrcode[pil]")
fi

if [ ${{#missing_deps[@]}} -ne 0 ]; then
    echo "❌ 缺少依赖: ${{missing_deps[@]}}"
    echo "📦 正在尝试安装依赖..."
    
    for dep in "${{missing_deps[@]}}"; do
        echo "安装 $dep..."
        pip3 install "$dep" --user --quiet
    done
    
    echo "✅ 依赖安装完成"
fi

# 查找Python并启动美化版应用
launch_app() {{
    local python_cmd="$1"
    echo "🐍 使用 $python_cmd 启动美化版RemoteSSL..."
    
    if command -v "$python_cmd" &> /dev/null; then
        "$python_cmd" beautiful_app.py
        return $?
    fi
    return 1
}}

# 尝试不同的Python路径
if launch_app "python3"; then
    echo "✅ 美化版应用启动成功"
elif launch_app "python"; then
    echo "✅ 美化版应用启动成功"
elif launch_app "/usr/bin/python3"; then
    echo "✅ 美化版应用启动成功"
elif launch_app "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3"; then
    echo "✅ 美化版应用启动成功"
elif launch_app "/opt/homebrew/bin/python3"; then
    echo "✅ 美化版应用启动成功"
else
    echo "❌ 未找到合适的Python环境"
    
    # 显示错误对话框
    osascript -e 'display dialog "RemoteSSL 美化版启动失败\\n\\n原因：未找到Python 3环境\\n\\n解决方案：\\n1. 安装Python 3.7+\\n2. 安装依赖: pip3 install rumps requests qrcode[pil]\\n3. 重新启动应用" buttons {{"确定"}} default button "确定" with title "RemoteSSL 美化版" with icon caution'
    exit 1
fi
"""
        
        launcher_path = self.app_dir / "Contents" / "MacOS" / self.app_name
        launcher_path.write_text(launcher_content)
        launcher_path.chmod(0o755)
        
        print("✅ 美化版启动器创建完成")
        
    def copy_source_files(self):
        """复制美化版源文件"""
        print("📦 复制美化版源文件...")
        
        resources_dir = self.app_dir / "Contents" / "Resources"
        
        # 复制美化版应用主文件
        if Path("beautiful_app.py").exists():
            shutil.copy2("beautiful_app.py", resources_dir)
            print("✅ 已复制美化版主程序")
        else:
            print("❌ beautiful_app.py 不存在")
            return False
        
        # 复制agent文件（用于终端连接）
        if Path("agent.py").exists():
            shutil.copy2("agent.py", resources_dir)
            print("✅ 已复制agent程序")
        
        # 创建美化版README
        readme_content = """🔗 RemoteSSL 美化版 v2.0

🎨 全新美化界面，完美移动端体验！

🌟 新特性:
• 美观现代的渐变色界面设计
• 完美的移动端响应式支持
• 流畅的用户交互体验
• 实时连接状态显示
• 二维码快速连接功能

🚀 使用方法:
1. 启动应用后在菜单栏找到 🔗 图标
2. 点击 "生成新凭据" 获取连接信息
3. 点击 "打开美化版客户端" 体验全新界面
4. 在美化版客户端输入凭据即可连接

📱 移动端支持:
• iOS Safari 浏览器完美适配
• Android Chrome 浏览器完美适配
• 响应式设计，自动适应屏幕大小
• 触控优化，操作流畅自然

⚙️ 高级功能:
• 服务器切换（本地/云端）
• 二维码分享连接信息
• 实时服务器状态监控
• 应用设置和重置功能

🎯 系统要求:
- macOS 10.15+ (Catalina 及以上)
- Python 3.7+
- 网络: 支持 WebSocket 连接

📦 依赖库:
- rumps (菜单栏应用支持)
- requests (HTTP 请求)
- qrcode[pil] (二维码生成)

🛠️ 故障排除:
如果应用无法启动，请运行:
pip3 install rumps requests qrcode[pil]

📧 技术支持: RemoteSSL 美化版团队
🌐 项目主页: https://github.com/remotessl/beautiful
"""
        
        readme_path = resources_dir / "README.txt"
        readme_path.write_text(readme_content, encoding='utf-8')
        print("✅ 美化版README创建完成")
        
        # 创建依赖文件
        requirements_content = """rumps>=0.3.0
requests>=2.25.0
qrcode[pil]>=7.0.0
"""
        
        requirements_path = resources_dir / "requirements_beautiful.txt"
        requirements_path.write_text(requirements_content)
        print("✅ 美化版依赖文件创建完成")
        
        return True
        
    def create_beautiful_dmg(self):
        """创建美化版DMG安装包"""
        print("📦 创建美化版DMG安装包...")
        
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
            
        # 创建美化版安装说明
        install_guide = """🔗 RemoteSSL 美化版安装指南

🎨 欢迎使用全新美化版RemoteSSL！

📥 快速安装:
1. 拖拽 RemoteSSL-Beautiful.app 到 Applications 文件夹
2. 在启动台找到 "RemoteSSL-Beautiful" 并启动
3. 在菜单栏找到 🔗 图标

🎯 首次使用:
1. 点击 🔗 → "生成新凭据"
2. 点击 🔗 → "打开美化版客户端"
3. 在美化版界面输入凭据
4. 享受全新的远程终端体验！

🌟 美化版新特性:
✅ 全新渐变色界面设计
✅ 完美移动端响应式支持
✅ 实时连接状态显示
✅ 二维码快速连接功能
✅ 流畅的动画效果
✅ 毛玻璃背景效果

📱 移动端使用:
• 点击 🔗 → "生成连接二维码"
• 用手机扫描二维码获取连接信息
• 在手机浏览器打开服务器地址
• 输入凭据即可在手机上使用终端

⚙️ 高级设置:
• 服务器切换（本地开发/云端生产）
• 实时状态监控
• 应用重置功能
• 临时文件清理

⚠️ 注意事项:
• 首次启动可能需要安装Python依赖
• 如遇到权限问题，请在系统偏好设置中允许通知
• 建议使用最新版本的macOS获得最佳体验

🔧 系统要求:
• macOS 10.15+ (Catalina 及以上)
• Python 3.7+ (通常系统自带)
• 网络连接支持WebSocket

🛠️ 技术支持:
• 内置故障排除和依赖自动安装
• 详细的错误提示和解决方案
• 完善的日志记录和调试信息

🎊 享受美化版RemoteSSL带来的全新体验！
"""
        
        guide_path = dmg_dir / "安装说明.txt"
        guide_path.write_text(install_guide, encoding='utf-8')
        
        # 创建版本说明
        changelog_content = """🔗 RemoteSSL 美化版 v2.0 更新日志

🎨 界面全面升级:
• 采用现代化渐变色设计
• 毛玻璃效果和阴影优化
• 响应式布局适配所有设备
• 流畅的动画和过渡效果

📱 移动端完美支持:
• iOS Safari 浏览器优化
• Android Chrome 浏览器优化
• 触控操作体验优化
• 屏幕自适应和方向支持

🚀 功能增强:
• 实时连接状态显示
• 二维码快速连接分享
• 服务器智能切换
• 终端大小自动适配

⚡ 性能优化:
• WebSocket连接稳定性提升
• 更快的页面加载速度
• 优化的内存使用
• 减少网络延迟

🛠️ 用户体验改进:
• 友好的错误提示信息
• 自动依赖检测和安装
• 完善的帮助和设置选项
• 一键重置和清理功能

🔧 技术架构升级:
• 模块化代码结构
• 更好的错误处理机制
• 增强的日志记录
• 跨平台兼容性改进

🎯 下个版本预告 (v2.1):
• 多语言界面支持
• 主题自定义功能
• 连接历史记录
• 文件传输功能

感谢使用RemoteSSL美化版！
"""
        
        changelog_path = dmg_dir / "更新日志.txt"
        changelog_path.write_text(changelog_content, encoding='utf-8')
        
        # 创建DMG
        dmg_path = f"{self.app_name}-v2.0.dmg"
        
        try:
            if Path(dmg_path).exists():
                os.remove(dmg_path)
                
            cmd = [
                "hdiutil", "create",
                "-volname", f"{self.app_name} v2.0",
                "-srcfolder", str(dmg_dir),
                "-ov",
                "-format", "UDZO",
                dmg_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                size = Path(dmg_path).stat().st_size / 1024 / 1024
                print(f"✅ 美化版DMG创建成功: {dmg_path} ({size:.1f} MB)")
                return True
            else:
                print(f"❌ DMG创建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 创建DMG时出错: {e}")
            return False
    
    def build(self):
        """执行美化版完整构建"""
        print("🚀 RemoteSSL 美化版构建开始")
        print("=" * 60)
        
        try:
            self.clean_build()
            self.create_app_structure()
            self.create_info_plist()  
            self.create_launcher()
            
            if not self.copy_source_files():
                return False
                
            print("✅ 美化版应用构建完成!")
            
            # 尝试创建DMG
            if shutil.which('hdiutil'):
                self.create_beautiful_dmg()
            else:
                print("ℹ️  跳过DMG创建 (需要macOS)")
                
            print("\\n🎉 美化版构建完成!")
            print("=" * 60)
            print(f"📁 应用位置: {self.app_dir}")
            
            if Path(f"{self.app_name}-v2.0.dmg").exists():
                print(f"💾 安装包: {self.app_name}-v2.0.dmg")
                
            print("\\n🧪 测试方法:")
            print(f"   open {self.app_dir}")
            print("   或安装DMG到应用程序文件夹")
            
            print("\\n🎨 美化版特色:")
            print("   • 全新渐变色界面")
            print("   • 完美移动端支持")
            print("   • 二维码快速连接")
            print("   • 实时状态显示")
            
            return True
            
        except Exception as e:
            print(f"❌ 美化版构建失败: {e}")
            return False

def main():
    """主函数"""
    builder = BeautifulAppBuilder()
    success = builder.build()
    
    if success:
        print("\\n✨ RemoteSSL 美化版构建成功！")
        print("🎨 用户现在可以享受全新的美化界面体验")
        print("📱 支持完美的移动端响应式设计")
        print("🚀 包含所有最新功能和性能优化")
    else:
        print("\\n💥 美化版构建失败，请检查错误信息")
        
    return success

if __name__ == "__main__":
    main()