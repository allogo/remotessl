#!/usr/bin/env python3
"""
RemoteSSL 简化版 GUI
解决启动问题
"""

import rumps
import subprocess
import webbrowser
import requests
import json

class SimpleRemoteSSLApp(rumps.App):
    def __init__(self):
        super(SimpleRemoteSSLApp, self).__init__("RemoteSSL", title="🔗")
        
        # 简化的菜单
        self.menu = [
            "🌐 打开网页客户端",
            "🔑 生成新凭据", 
            "📊 查看服务器状态",
            None,  # 分割线
            "❓ 关于",
            "❌ 退出"
        ]
        
        self.server_url = "https://cmd.nukienx.com"
        print(f"SimpleRemoteSSL 启动完成，服务器: {self.server_url}")
    
    @rumps.clicked("🌐 打开网页客户端")
    def open_web_client(self, sender):
        """打开网页客户端"""
        print("打开网页客户端...")
        webbrowser.open(self.server_url)
        rumps.notification(
            title="RemoteSSL",
            subtitle="已打开网页客户端",
            message=self.server_url
        )
    
    @rumps.clicked("🔑 生成新凭据")
    def generate_credentials(self, sender):
        """生成新凭据"""
        print("生成新凭据...")
        try:
            response = requests.get(f"{self.server_url}/api/generate_credentials", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            agent_id = data["agent_id"]
            password = data["password"]
            
            message = f"""新凭据已生成：

Agent ID: {agent_id}
密码: {password}

Web 客户端: {self.server_url}"""
            
            rumps.alert(
                title="RemoteSSL - 新凭据",
                message=message,
                ok="确定"
            )
            
            rumps.notification(
                title="RemoteSSL",
                subtitle="新凭据已生成",
                message=f"ID: {agent_id} | 密码: {password}"
            )
            
        except Exception as e:
            rumps.alert(
                title="生成凭据失败",
                message=f"无法连接服务器: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("📊 查看服务器状态")
    def show_status(self, sender):
        """显示服务器状态"""
        print("查看服务器状态...")
        try:
            response = requests.get(f"{self.server_url}/api/status", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            message = f"""服务器状态:

在线 Agent: {data['agents_online']}
连接客户端: {data['clients_connected']}
服务器: {self.server_url}

状态: 正常运行 ✅"""
            
            rumps.alert(
                title="RemoteSSL - 服务器状态",
                message=message,
                ok="确定"
            )
            
        except Exception as e:
            rumps.alert(
                title="服务器状态检查失败",
                message=f"无法连接服务器: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("❓ 关于")
    def about(self, sender):
        """关于信息"""
        message = """RemoteSSL 简化版客户端 v1.0

🔗 远程终端穿透系统
• 安全的内网穿透
• 6位数字密码认证  
• Web 客户端访问
• 全球远程终端

服务器: cmd.nukienx.com
开发: Claude Code Assistant"""
        
        rumps.alert(
            title="关于 RemoteSSL",
            message=message,
            ok="确定"
        )
    
    @rumps.clicked("❌ 退出")
    def quit_app(self, sender):
        """退出应用"""
        print("退出 RemoteSSL")
        rumps.quit_application()

def main():
    """主函数"""
    print("🚀 启动 RemoteSSL 简化版...")
    
    # 检查网络连接
    try:
        response = requests.get("https://cmd.nukienx.com/api/status", timeout=5)
        print(f"✅ 服务器连接正常: {response.status_code}")
    except Exception as e:
        print(f"⚠️  服务器连接测试失败: {e}")
    
    # 创建并启动应用
    app = SimpleRemoteSSLApp()
    
    # 显示启动通知
    rumps.notification(
        title="RemoteSSL",
        subtitle="应用已启动",
        message="请在菜单栏找到 🔗 图标"
    )
    
    print("📱 应用已启动，请在菜单栏找到 🔗 图标")
    print("如果看不到图标，请检查系统偏好设置中的通知权限")
    
    app.run()

if __name__ == "__main__":
    main()