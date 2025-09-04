#!/usr/bin/env python3
"""
创建 RemoteSSL.dmg 安装包
"""

import os
import subprocess
import shutil
from pathlib import Path

def create_dmg():
    """创建 DMG 安装包"""
    print("📦 创建 DMG 安装包...")
    
    app_name = "RemoteSSL"
    build_dir = Path("build")
    dmg_dir = build_dir / "dmg"
    
    # 清理并创建 DMG 目录
    if dmg_dir.exists():
        shutil.rmtree(dmg_dir)
    dmg_dir.mkdir(parents=True)
    
    # 复制 app 到 DMG 目录
    app_src = build_dir / f"{app_name}.app"
    if not app_src.exists():
        print("❌ 请先运行 build_app.py 构建应用")
        return False
        
    shutil.copytree(app_src, dmg_dir / f"{app_name}.app")
    
    # 创建应用程序快捷方式
    applications_link = dmg_dir / "Applications"
    if not applications_link.exists():
        os.symlink("/Applications", applications_link)
    
    # 创建说明文件
    readme_content = """🔗 RemoteSSL Mac 客户端

安装说明:
1. 将 RemoteSSL.app 拖拽到 Applications 文件夹
2. 在启动台找到并启动 RemoteSSL
3. 在菜单栏找到 🔗 图标
4. 点击配置服务器地址: wss://cmd.nukienx.com

首次使用:
• 配置 → 输入服务器地址
• 生成新凭据 → 获取连接信息
• 启动连接 → 开始远程访问

功能特性:
✅ 菜单栏常驻运行
✅ 一键连接云服务器
✅ 6位数字密码
✅ 二维码分享
✅ 全球内网穿透

技术支持: https://cmd.nukienx.com
"""
    
    readme_path = dmg_dir / "使用说明.txt"
    readme_path.write_text(readme_content, encoding='utf-8')
    
    # 使用 hdiutil 创建 DMG
    dmg_path = f"{app_name}-Installer.dmg"
    
    try:
        # 删除已存在的 DMG
        if Path(dmg_path).exists():
            os.remove(dmg_path)
            
        # 创建 DMG
        cmd = [
            "hdiutil", "create",
            "-volname", f"{app_name}",
            "-srcfolder", str(dmg_dir),
            "-ov",
            "-format", "UDZO",
            dmg_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ DMG 创建成功: {dmg_path}")
            
            # 获取文件大小
            size = Path(dmg_path).stat().st_size / 1024 / 1024
            print(f"📏 文件大小: {size:.1f} MB")
            
            return True
        else:
            print(f"❌ DMG 创建失败: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ 需要 hdiutil 工具 (仅在 macOS 上可用)")
        return False
    except Exception as e:
        print(f"❌ 创建 DMG 时出错: {e}")
        return False

def create_zip_package():
    """创建 ZIP 安装包 (跨平台兼容)"""
    print("📦 创建 ZIP 安装包...")
    
    import zipfile
    
    app_name = "RemoteSSL"
    build_dir = Path("build")
    app_path = build_dir / f"{app_name}.app"
    
    if not app_path.exists():
        print("❌ 请先运行 build_app.py 构建应用")
        return False
    
    zip_path = f"{app_name}-Mac-Client.zip"
    
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # 添加 .app 文件夹
            for root, dirs, files in os.walk(app_path):
                for file in files:
                    file_path = Path(root) / file
                    arc_path = file_path.relative_to(build_dir)
                    zipf.write(file_path, arc_path)
            
            # 添加安装脚本
            install_script = Path("install_remotessl.sh")
            if install_script.exists():
                zipf.write(install_script, "install_remotessl.sh")
                
            # 添加说明文件
            readme_content = """RemoteSSL Mac 客户端

安装方法:
1. 解压此文件
2. 运行: ./install_remotessl.sh
   或者手动拖拽 RemoteSSL.app 到应用程序文件夹

使用方法:
1. 启动 RemoteSSL 应用
2. 在菜单栏找到 🔗 图标
3. 配置服务器: wss://cmd.nukienx.com
4. 生成凭据并连接

系统要求:
- macOS 10.15+
- Python 3.7+

更多信息: https://cmd.nukienx.com
"""
            zipf.writestr("README.txt", readme_content)
            
        size = Path(zip_path).stat().st_size / 1024 / 1024
        print(f"✅ ZIP 创建成功: {zip_path}")
        print(f"📏 文件大小: {size:.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建 ZIP 时出错: {e}")
        return False

def main():
    """主函数"""
    print("📦 RemoteSSL 打包工具")
    print("==================")
    
    # 尝试创建 DMG (macOS only)
    if os.name == 'posix' and shutil.which('hdiutil'):
        create_dmg()
    else:
        print("ℹ️  跳过 DMG 创建 (仅支持 macOS)")
    
    # 创建 ZIP 包 (跨平台)
    create_zip_package()
    
    print("")
    print("🎉 打包完成！")
    print("")
    print("📁 生成的安装包:")
    
    packages = [
        "RemoteSSL-Installer.dmg",
        "RemoteSSL-Mac-Client.zip"
    ]
    
    for package in packages:
        if Path(package).exists():
            size = Path(package).stat().st_size / 1024 / 1024
            print(f"   ✅ {package} ({size:.1f} MB)")
    
    print("")
    print("🚀 分发方法:")
    print("   • 发送给用户下载安装")
    print("   • 上传到网站提供下载")
    print("   • 通过邮件/聊天工具分享")

if __name__ == "__main__":
    main()