#!/usr/bin/env python3
"""
RemoteSSL 直接运行版本
解决所有启动问题的简化版本
"""

import rumps
import subprocess
import webbrowser
import requests
import json
import sys
import os

class DirectRemoteSSLApp(rumps.App):
    def __init__(self):
        super(DirectRemoteSSLApp, self).__init__("RemoteSSL", title="🔗")
        
        # 简化菜单 - 只保留核心功能
        self.menu = [
            "🌐 打开网页客户端",
            "🔑 生成新凭据", 
            "📊 查看服务器状态",
            None,  # 分割线
            "❓ 关于",
            "❌ 退出"
        ]
        
        # 本地测试服务器
        self.server_url = "http://localhost:9000"
        
        print(f"🚀 RemoteSSL 启动成功")
        print(f"📍 服务器: {self.server_url}")
        print(f"🖥️  请在菜单栏找到 🔗 图标")
    
    @rumps.clicked("🌐 打开网页客户端")
    def open_web_client(self, sender):
        """打开网页客户端"""
        print("🌐 打开网页客户端...")
        webbrowser.open(self.server_url)
        
        rumps.notification(
            title="RemoteSSL",
            subtitle="已打开网页客户端", 
            message=self.server_url
        )
    
    @rumps.clicked("🔑 生成新凭据")
    def generate_credentials(self, sender):
        """生成新凭据"""
        print("🔑 生成新凭据...")
        
        try:
            response = requests.get(f"{self.server_url}/api/generate_credentials", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            agent_id = data["agent_id"]
            password = data["password"]
            
            message = f"""🎉 新凭据已生成

🆔 Agent ID: {agent_id}
🔐 密码: {password}

🌐 Web客户端: {self.server_url}

📱 使用方法:
1. 打开网页客户端
2. 输入上面的ID和密码
3. 享受远程终端控制！"""
            
            rumps.alert(
                title="RemoteSSL - 连接凭据",
                message=message,
                ok="确定"
            )
            
            print(f"✅ 凭据生成成功: ID={agent_id}, 密码={password}")
            
        except requests.exceptions.RequestException as e:
            error_msg = f"❌ 网络连接失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="连接失败",
                message=f"无法连接到服务器\n\n错误: {str(e)}\n\n请检查网络连接",
                ok="确定"
            )
        except Exception as e:
            error_msg = f"❌ 生成凭据失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="生成失败", 
                message=f"生成凭据时出错\n\n错误: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("📊 查看服务器状态")
    def show_status(self, sender):
        """显示服务器状态"""
        print("📊 查看服务器状态...")
        
        try:
            response = requests.get(f"{self.server_url}/api/status", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            message = f"""📊 服务器状态报告

🟢 状态: 正常运行
👥 在线Agent: {data.get('agents_online', 0)}
🔌 连接客户端: {data.get('clients_connected', 0)}
🌍 服务器: cmd.nukienx.com

✅ 一切正常，可以正常使用！"""
            
            rumps.alert(
                title="RemoteSSL - 服务器状态",
                message=message,
                ok="确定"
            )
            
            print("✅ 服务器状态正常")
            
        except Exception as e:
            error_msg = f"❌ 服务器状态检查失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="状态检查失败",
                message=f"无法获取服务器状态\n\n错误: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("❓ 关于")
    def about(self, sender):
        """关于信息"""
        message = """🔗 RemoteSSL 远程终端系统 v1.0

🌟 功能特性:
• 🔒 安全的远程终端访问
• 🌍 全球网络穿透技术
• 🔐 6位数字密码认证
• 🌐 Web客户端支持
• 📱 iOS客户端支持

🏢 技术规格:
• WebSocket加密传输
• 云服务器: cmd.nukienx.com
• 支持多终端会话
• 实时终端交互

👨‍💻 开发: Claude Code Assistant
📧 支持: https://cmd.nukienx.com"""
        
        rumps.alert(
            title="关于 RemoteSSL",
            message=message,
            ok="确定"
        )
    
    @rumps.clicked("❌ 退出")
    def quit_app(self, sender):
        """退出应用"""
        print("👋 退出 RemoteSSL")
        rumps.quit_application()

def main():
    """主函数"""
    print("🚀 RemoteSSL 直接运行版启动中...")
    print("=" * 50)
    
    # 检查网络连接
    try:
        print("🔍 检查服务器连接...")
        response = requests.get("http://localhost:9000/api/status", timeout=5)
        print(f"✅ 服务器连接正常 (状态码: {response.status_code})")
    except Exception as e:
        print(f"⚠️  服务器连接测试失败: {e}")
        print("🔄 应用仍将启动，请稍后重试连接")
    
    # 检查Python版本
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"🐍 Python版本: {python_version}")
    
    # 检查关键依赖
    try:
        import rumps
        import requests
        print("✅ 核心依赖检查通过")
    except ImportError as e:
        print(f"❌ 依赖缺失: {e}")
        print("📦 请安装: pip3 install rumps requests")
        return False
    
    print("🎯 创建应用...")
    
    # 创建并启动应用
    app = DirectRemoteSSLApp()
    
    print("🔔 显示启动通知...")
    
    # 显示启动通知
    try:
        rumps.notification(
            title="🔗 RemoteSSL",
            subtitle="应用已成功启动！",
            message="请在菜单栏找到 🔗 图标开始使用"
        )
    except Exception as e:
        print(f"⚠️  通知显示失败: {e}")
    
    print("✨ 应用启动完成!")
    print("📍 请在菜单栏找到 🔗 图标")
    print("🎮 点击图标开始使用RemoteSSL")
    print("=" * 50)
    
    # 启动应用事件循环
    try:
        app.run()
    except KeyboardInterrupt:
        print("\\n👋 用户手动退出")
    except Exception as e:
        print(f"❌ 应用运行时错误: {e}")
        return False
    
    print("👋 RemoteSSL 已退出")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("❌ 应用启动失败")
        sys.exit(1)
    else:
        print("✅ 应用正常退出")
        sys.exit(0)