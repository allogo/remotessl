#!/usr/bin/env python3
"""
构建简单可靠的 RemoteSSL Mac 应用
修复所有启动问题
"""

import os
import shutil
import subprocess
from pathlib import Path

class SimpleAppBuilder:
    def __init__(self):
        self.app_name = "RemoteSSL"
        self.bundle_id = "com.remotessl.simple"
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
        print("📁 创建应用结构...")
        
        # 创建应用目录结构
        directories = [
            self.app_dir / "Contents",
            self.app_dir / "Contents" / "MacOS", 
            self.app_dir / "Contents" / "Resources",
            self.app_dir / "Contents" / "Frameworks"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        print("✅ 应用结构创建完成")
        
    def create_info_plist(self):
        """创建 Info.plist"""
        print("📄 创建 Info.plist...")
        
        info_plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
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
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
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
</plist>"""
        
        info_plist_path = self.app_dir / "Contents" / "Info.plist"
        info_plist_path.write_text(info_plist_content)
        
        print("✅ Info.plist 创建完成")
        
    def create_launcher(self):
        """创建启动器脚本"""
        print("🚀 创建启动器...")
        
        launcher_content = f"""#!/bin/bash
# RemoteSSL 简单启动器

# 获取应用目录
APP_DIR="$(dirname "$0")/.."
RESOURCES_DIR="$APP_DIR/Contents/Resources"

# 设置环境
export PYTHONPATH="$RESOURCES_DIR:$PYTHONPATH"

# 切换到资源目录
cd "$RESOURCES_DIR"

# 查找 Python 并启动应用
if command -v python3 &> /dev/null; then
    echo "使用 python3 启动RemoteSSL..."
    python3 direct_app.py
elif command -v python &> /dev/null; then
    echo "使用 python 启动RemoteSSL..."
    python direct_app.py  
else
    # 尝试系统Python路径
    if [ -f "/usr/bin/python3" ]; then
        echo "使用系统 Python3 启动RemoteSSL..."
        /usr/bin/python3 direct_app.py
    elif [ -f "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3" ]; then
        echo "使用框架 Python3 启动RemoteSSL..."
        /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 direct_app.py
    else
        echo "❌ 未找到 Python，无法启动应用"
        osascript -e 'display dialog "未找到 Python 环境\\n\\n请安装 Python 3.7+ 后重试" buttons {{"确定"}} default button "确定"'
        exit 1
    fi
fi
"""
        
        launcher_path = self.app_dir / "Contents" / "MacOS" / self.app_name
        launcher_path.write_text(launcher_content)
        launcher_path.chmod(0o755)
        
        print("✅ 启动器创建完成")
        
    def copy_source_files(self):
        """复制源文件"""
        print("📦 复制源文件...")
        
        resources_dir = self.app_dir / "Contents" / "Resources"
        
        # 复制直接运行版本
        if Path("direct_app.py").exists():
            shutil.copy2("direct_app.py", resources_dir)
            print("✅ 已复制 direct_app.py")
        else:
            print("❌ direct_app.py 不存在")
            return False
            
        # 创建简单的README
        readme_content = """🔗 RemoteSSL 简单版

这是 RemoteSSL 的简化版本，预配置连接到:
🌍 https://cmd.nukienx.com

使用方法:
1. 启动应用后在菜单栏找到 🔗 图标
2. 点击 "生成新凭据"
3. 使用生成的ID和密码连接

无需复杂配置，开箱即用！

系统要求:
- macOS 10.15+
- Python 3.7+

安装依赖 (如果需要):
pip3 install rumps requests

技术支持: https://cmd.nukienx.com
"""
        
        readme_path = resources_dir / "README.txt"
        readme_path.write_text(readme_content)
        print("✅ README 创建完成")
        
        return True
        
    def create_simple_dmg(self):
        """创建简单的DMG包"""
        print("📦 创建 DMG 安装包...")
        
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
            
        # 创建安装说明
        install_guide = """🔗 RemoteSSL 安装指南

📥 安装步骤:
1. 拖拽 RemoteSSL.app 到 Applications 文件夹
2. 在启动台找到 RemoteSSL 并启动
3. 在菜单栏找到 🔗 图标

🔧 首次使用:
1. 点击 🔗 → 生成新凭据
2. 记下显示的 Agent ID 和 6位密码  
3. 打开 https://cmd.nukienx.com
4. 输入凭据享受远程终端！

⚠️  注意事项:
• 需要 Python 3.7+ 环境
• 如果无法启动，请运行: pip3 install rumps requests
• 首次启动可能需要授权通知权限

🌟 特性:
✅ 菜单栏常驻运行
✅ 无需配置服务器
✅ 6位数字密码
✅ 全球内网穿透  
✅ Web客户端支持

📧 技术支持: https://cmd.nukienx.com
"""
        
        guide_path = dmg_dir / "安装说明.txt"
        guide_path.write_text(install_guide, encoding='utf-8')
        
        # 创建DMG
        dmg_path = f"{self.app_name}-Simple.dmg"
        
        try:
            if Path(dmg_path).exists():
                os.remove(dmg_path)
                
            cmd = [
                "hdiutil", "create",
                "-volname", f"{self.app_name} 简单版",
                "-srcfolder", str(dmg_dir),
                "-ov",
                "-format", "UDZO",
                dmg_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                size = Path(dmg_path).stat().st_size / 1024 / 1024
                print(f"✅ DMG 创建成功: {dmg_path} ({size:.1f} MB)")
                return True
            else:
                print(f"❌ DMG 创建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 创建 DMG 时出错: {e}")
            return False
    
    def build(self):
        """执行完整构建"""
        print("🚀 RemoteSSL 简单版构建开始")
        print("=" * 50)
        
        try:
            self.clean_build()
            self.create_app_structure()
            self.create_info_plist()  
            self.create_launcher()
            
            if not self.copy_source_files():
                return False
                
            print("✅ 应用构建完成!")
            
            # 尝试创建DMG
            if shutil.which('hdiutil'):
                self.create_simple_dmg()
            else:
                print("ℹ️  跳过 DMG 创建 (需要 macOS)")
                
            print("\\n🎉 构建完成!")
            print("=" * 50)
            print(f"📁 应用位置: {self.app_dir}")
            
            if Path(f"{self.app_name}-Simple.dmg").exists():
                print(f"💾 安装包: {self.app_name}-Simple.dmg")
                
            print("\\n🧪 测试方法:")
            print(f"   open {self.app_dir}")
            print("   或拖拽到应用程序文件夹")
            
            return True
            
        except Exception as e:
            print(f"❌ 构建失败: {e}")
            return False

def main():
    """主函数"""
    builder = SimpleAppBuilder()
    success = builder.build()
    
    if success:
        print("\\n✨ RemoteSSL 简单版构建成功！")
        print("现在用户可以直接安装使用，无需复杂配置")
    else:
        print("\\n💥 构建失败，请检查错误信息")
        
    return success

if __name__ == "__main__":
    main()