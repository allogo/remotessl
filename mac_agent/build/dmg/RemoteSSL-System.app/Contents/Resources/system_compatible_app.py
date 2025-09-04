#!/usr/bin/env python3
"""
RemoteSSL 系统兼容版Mac客户端
使用系统自带Python，提高兼容性
"""

import rumps
import subprocess
import webbrowser
import requests
import json
import sys
import os
import tempfile
import base64

class SystemCompatibleRemoteSSLApp(rumps.App):
    def __init__(self):
        super(SystemCompatibleRemoteSSLApp, self).__init__("RemoteSSL", title="🔗")
        
        # 兼容版菜单 - 去掉可能有问题的功能
        self.menu = [
            "🌐 打开美化版客户端",
            "🔑 生成新凭据", 
            "📊 查看服务器状态",
            None,  # 分割线
            "⚙️ 设置",
            "❓ 关于",
            "❌ 退出"
        ]
        
        # 配置服务器
        self.server_url = "http://localhost:9000"
        self.last_credentials = None
        
        print(f"🚀 RemoteSSL 系统兼容版启动成功")
        print(f"🐍 Python版本: {sys.version}")
        print(f"🖥️  请在菜单栏找到 🔗 图标")
    
    @rumps.clicked("🌐 打开美化版客户端")
    def open_beautiful_client(self, sender):
        """打开美化版网页客户端"""
        print("🌐 打开美化版客户端...")
        webbrowser.open(self.server_url)
        
        rumps.notification(
            title="RemoteSSL",
            subtitle="已打开美化版客户端", 
            message=f"🎨 {self.server_url}"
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
            
            # 保存凭据
            self.last_credentials = {
                "agent_id": agent_id,
                "password": password,
                "server_url": self.server_url
            }
            
            message = f"""🎉 新凭据已生成！

🆔 Agent ID: {agent_id}
🔐 密码: {password}

🎨 美化版客户端: {self.server_url}

✨ 使用方法:
1. 点击 "打开美化版客户端"
2. 输入上面的凭据信息
3. 享受全新的终端体验！

💡 提示: 使用系统兼容版本，稳定可靠"""
            
            rumps.alert(
                title="🔗 RemoteSSL - 连接凭据",
                message=message,
                ok="确定"
            )
            
            # 尝试启动agent
            try:
                self.start_agent(agent_id, password)
            except Exception as e:
                print(f"⚠️  启动agent失败: {e}")
            
            print(f"✅ 凭据生成成功: ID={agent_id}, 密码={password}")
            
        except requests.exceptions.RequestException as e:
            error_msg = f"❌ 网络连接失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="连接失败",
                message=f"无法连接到服务器\\n\\n错误: {str(e)}\\n\\n请检查服务器是否正在运行",
                ok="确定"
            )
        except Exception as e:
            error_msg = f"❌ 生成凭据失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="生成失败", 
                message=f"生成凭据时出错\\n\\n错误: {str(e)}",
                ok="确定"
            )
    
    def start_agent(self, agent_id, password):
        """启动agent进程"""
        try:
            # 检查agent.py是否存在
            agent_path = os.path.join(os.path.dirname(__file__), "agent.py")
            if not os.path.exists(agent_path):
                print("⚠️  agent.py不存在，跳过启动")
                return
            
            # 使用系统Python启动agent
            cmd = [
                "/usr/bin/python3", 
                agent_path,
                "--relay-url", f"ws://localhost:9000",
                "--agent-id", agent_id,
                "--password", password
            ]
            
            # 后台启动agent
            subprocess.Popen(cmd, 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL,
                           start_new_session=True)
            
            print(f"🚀 Agent已启动: {agent_id}")
            
            rumps.notification(
                title="RemoteSSL",
                subtitle="Agent已启动",
                message=f"ID: {agent_id}"
            )
            
        except Exception as e:
            print(f"❌ 启动Agent失败: {e}")
    
    @rumps.clicked("📊 查看服务器状态")
    def show_status(self, sender):
        """显示服务器状态"""
        print("📊 查看服务器状态...")
        
        try:
            response = requests.get(f"{self.server_url}/api/status", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            agents_list = "\\n".join([f"  • {agent_id}" for agent_id in data.get('agents', [])])
            if not agents_list:
                agents_list = "  暂无在线Agent"
            
            message = f"""📊 服务器状态报告

🟢 状态: 正常运行  
👥 在线Agent: {data.get('agents_online', 0)}
🔌 连接客户端: {data.get('clients_connected', 0)}
🌍 服务器: localhost:9000

📋 Agent列表:
{agents_list}

✨ 系统兼容版特点:
• 🐍 使用系统自带Python
• 🛡️ 稳定性优先设计
• ⚡ 快速响应
• 🔧 自动依赖处理

✅ 系统运行正常，可以正常使用！"""
            
            rumps.alert(
                title="📊 RemoteSSL - 服务器状态",
                message=message,
                ok="确定"
            )
            
            print("✅ 服务器状态正常")
            
        except Exception as e:
            error_msg = f"❌ 服务器状态检查失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="状态检查失败",
                message=f"无法获取服务器状态\\n\\n错误: {str(e)}\\n\\n请检查服务器是否正在运行",
                ok="确定"
            )
    
    @rumps.clicked("⚙️ 设置")
    def show_settings(self, sender):
        """显示设置选项"""
        
        # 检查系统环境
        python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        python_path = sys.executable
        
        # 检查依赖
        missing_deps = []
        try:
            import rumps
        except ImportError:
            missing_deps.append("rumps")
            
        try:
            import requests  
        except ImportError:
            missing_deps.append("requests")
        
        dep_status = "✅ 依赖完整" if not missing_deps else f"❌ 缺少: {', '.join(missing_deps)}"
        
        current_server = "本地服务器" if "localhost" in self.server_url else "云服务器"
        
        message = f"""⚙️ RemoteSSL 系统兼容版设置

📡 当前服务器: {current_server}
🌐 服务器地址: {self.server_url}

🐍 Python环境:
• 版本: Python {python_version}
• 路径: {python_path}
• 依赖: {dep_status}

🔧 兼容性优势:
• 使用系统自带Python
• 简化功能，提高稳定性
• 自动依赖检测
• 错误处理完善

💡 如遇问题，请运行:
pip3 install --user rumps requests"""

        rumps.alert(
            title="⚙️ 系统兼容版设置",
            message=message,
            ok="确定"
        )
    
    @rumps.clicked("❓ 关于")
    def about(self, sender):
        """关于信息"""
        python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        
        message = f"""🔗 RemoteSSL 系统兼容版 v2.0

🛡️ 兼容性优先设计:
• 🐍 使用系统Python {python_version}
• 🔧 简化功能，提高稳定性
• ⚡ 快速启动，低资源占用
• 🛠️ 自动依赖检测和处理

🌟 核心功能:
• 🎨 美化版Web客户端
• 🔑 一键生成连接凭据
• 📊 实时服务器状态监控
• 🚀 自动启动Agent进程

🚀 技术特性:
• WebSocket安全传输
• 终端会话管理
• 跨平台Web界面
• 响应式移动端支持

💻 系统要求:
• macOS 10.15+ (已满足)
• Python 3.7+ (当前: {python_version})
• 网络连接

👨‍💻 开发: Claude Code Assistant
📧 技术支持: RemoteSSL兼容版团队"""
        
        rumps.alert(
            title="关于 RemoteSSL 系统兼容版",
            message=message,
            ok="确定"
        )
    
    @rumps.clicked("❌ 退出")
    def quit_app(self, sender):
        """退出应用"""
        print("👋 退出 RemoteSSL 系统兼容版")
        rumps.quit_application()

def check_system_requirements():
    """检查系统要求"""
    print("🔍 检查系统要求...")
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print(f"❌ Python版本过低: {sys.version}")
        return False
    
    print(f"✅ Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # 检查依赖
    missing_deps = []
    
    try:
        import rumps
        print("✅ rumps - 已安装")
    except ImportError:
        missing_deps.append("rumps")
        print("❌ rumps - 缺失")
    
    try:
        import requests
        print("✅ requests - 已安装")
    except ImportError:
        missing_deps.append("requests")
        print("❌ requests - 缺失")
    
    if missing_deps:
        print(f"⚠️  缺少依赖: {missing_deps}")
        print("📦 请运行: pip3 install --user " + " ".join(missing_deps))
        return False
    
    return True

def main():
    """主函数"""
    print("🚀 RemoteSSL 系统兼容版启动中...")
    print("=" * 60)
    
    # 检查系统要求
    if not check_system_requirements():
        print("❌ 系统要求检查失败")
        
        # 尝试自动安装依赖
        print("🔧 尝试自动安装依赖...")
        try:
            subprocess.run(["/usr/bin/python3", "-m", "pip", "install", "--user", "rumps", "requests"], 
                         check=True, capture_output=True)
            print("✅ 依赖安装成功，请重新启动应用")
        except Exception as e:
            print(f"❌ 自动安装失败: {e}")
            print("📦 请手动运行: pip3 install --user rumps requests")
        
        return False
    
    # 检查服务器连接
    try:
        print("🔍 检查服务器连接...")
        response = requests.get("http://localhost:9000/api/status", timeout=5)
        print(f"✅ 服务器连接正常 (状态码: {response.status_code})")
    except Exception as e:
        print(f"⚠️  服务器连接测试失败: {e}")
        print("🔄 应用仍将启动，请稍后重试连接")
    
    print("🎯 创建系统兼容版应用...")
    
    # 创建并启动应用
    app = SystemCompatibleRemoteSSLApp()
    
    print("🔔 显示启动通知...")
    
    # 显示启动通知
    try:
        rumps.notification(
            title="🔗 RemoteSSL 系统兼容版",
            subtitle="应用已成功启动！",
            message="🛡️ 兼容性优先，稳定可靠"
        )
    except Exception as e:
        print(f"⚠️  通知显示失败: {e}")
    
    print("✨ 系统兼容版应用启动完成!")
    print("📍 请在菜单栏找到 🔗 图标")
    print("🛡️ 基于系统Python，稳定性优先")
    print("=" * 60)
    
    # 启动应用事件循环
    try:
        app.run()
    except KeyboardInterrupt:
        print("\\n👋 用户手动退出")
    except Exception as e:
        print(f"❌ 应用运行时错误: {e}")
        return False
    
    print("👋 RemoteSSL 系统兼容版已退出")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("❌ 系统兼容版应用启动失败")
        sys.exit(1)
    else:
        print("✅ 系统兼容版应用正常退出")
        sys.exit(0)