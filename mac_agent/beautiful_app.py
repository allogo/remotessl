#!/usr/bin/env python3
"""
RemoteSSL 美化版Mac客户端
适配新的美化服务器
"""

import rumps
import subprocess
import webbrowser
import requests
import json
import sys
import os
import qrcode
from io import BytesIO
import base64

class BeautifulRemoteSSLApp(rumps.App):
    def __init__(self):
        super(BeautifulRemoteSSLApp, self).__init__("RemoteSSL", title="🔗")
        
        # 美化版菜单
        self.menu = [
            "🌐 打开美化版客户端",
            "🔑 生成新凭据", 
            "📱 生成连接二维码",
            "📊 查看服务器状态",
            None,  # 分割线
            "⚙️ 设置",
            "❓ 关于",
            "❌ 退出"
        ]
        
        # 配置美化版服务器
        self.server_url = "http://localhost:9000"
        self.last_credentials = None
        
        print(f"🚀 RemoteSSL 美化版启动成功")
        print(f"🎨 美化版服务器: {self.server_url}")
        print(f"🖥️  请在菜单栏找到 🔗 图标")
    
    @rumps.clicked("🌐 打开美化版客户端")
    def open_beautiful_client(self, sender):
        """打开美化版网页客户端"""
        print("🌐 打开美化版客户端...")
        webbrowser.open(self.server_url)
        
        rumps.notification(
            title="RemoteSSL 美化版",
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
            
            # 保存最新凭据用于生成二维码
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

💡 提示: 可以点击 "生成连接二维码" 方便移动设备连接"""
            
            rumps.alert(
                title="🔗 RemoteSSL - 连接凭据",
                message=message,
                ok="确定"
            )
            
            print(f"✅ 凭据生成成功: ID={agent_id}, 密码={password}")
            
        except requests.exceptions.RequestException as e:
            error_msg = f"❌ 网络连接失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="连接失败",
                message=f"无法连接到美化版服务器\\n\\n错误: {str(e)}\\n\\n请检查服务器是否正在运行",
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
    
    @rumps.clicked("📱 生成连接二维码")
    def generate_qr_code(self, sender):
        """生成连接二维码"""
        print("📱 生成连接二维码...")
        
        if not self.last_credentials:
            # 如果没有凭据，先生成一个
            try:
                response = requests.get(f"{self.server_url}/api/generate_credentials", timeout=10)
                response.raise_for_status()
                data = response.json()
                
                self.last_credentials = {
                    "agent_id": data["agent_id"],
                    "password": data["password"],
                    "server_url": self.server_url
                }
            except Exception as e:
                rumps.alert(
                    title="生成二维码失败",
                    message=f"无法生成新凭据: {str(e)}",
                    ok="确定"
                )
                return
        
        try:
            # 创建连接信息JSON
            connect_info = {
                "type": "remotessl_connect",
                "agent_id": self.last_credentials["agent_id"],
                "password": self.last_credentials["password"],
                "server_url": self.last_credentials["server_url"],
                "app_name": "RemoteSSL 美化版"
            }
            
            # 生成二维码数据
            qr_data = json.dumps(connect_info)
            
            # 创建二维码
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # 创建二维码图片
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # 保存到临时文件
            temp_path = "/tmp/remotessl_qr.png"
            qr_img.save(temp_path)
            
            # 显示信息
            message = f"""📱 连接二维码已生成！

🆔 Agent ID: {self.last_credentials["agent_id"]}
🔐 密码: {self.last_credentials["password"]}
🌐 服务器: {self.last_credentials["server_url"]}

📲 使用方法:
• 用手机扫描二维码获取连接信息
• 或直接在移动设备浏览器打开: {self.last_credentials["server_url"]}
• 输入上述凭据即可连接

💡 二维码已保存到: {temp_path}"""

            rumps.alert(
                title="📱 RemoteSSL - 连接二维码",
                message=message,
                ok="确定"
            )
            
            # 打开二维码图片
            subprocess.run(["open", temp_path], check=False)
            
            print(f"✅ 二维码生成成功: {temp_path}")
            
        except Exception as e:
            rumps.alert(
                title="生成二维码失败",
                message=f"无法生成连接二维码\\n\\n错误: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("📊 查看服务器状态")
    def show_status(self, sender):
        """显示美化版服务器状态"""
        print("📊 查看服务器状态...")
        
        try:
            response = requests.get(f"{self.server_url}/api/status", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            agents_list = "\\n".join([f"  • {agent_id}" for agent_id in data.get('agents', [])])
            if not agents_list:
                agents_list = "  暂无在线Agent"
            
            message = f"""📊 美化版服务器状态报告

🟢 状态: 正常运行
👥 在线Agent: {data.get('agents_online', 0)}
🔌 连接客户端: {data.get('clients_connected', 0)}
🌍 服务器: localhost:9000

📋 Agent列表:
{agents_list}

✨ 美化版特性:
• 🎨 全新美观界面
• 📱 完美移动端支持  
• 🚀 更快的连接速度
• 💫 流畅的用户体验

✅ 系统运行正常，可以正常使用！"""
            
            rumps.alert(
                title="📊 RemoteSSL - 服务器状态",
                message=message,
                ok="确定"
            )
            
            print("✅ 美化版服务器状态正常")
            
        except Exception as e:
            error_msg = f"❌ 服务器状态检查失败: {str(e)}"
            print(error_msg)
            
            rumps.alert(
                title="状态检查失败",
                message=f"无法获取美化版服务器状态\\n\\n错误: {str(e)}\\n\\n请检查服务器是否正在运行",
                ok="确定"
            )
    
    @rumps.clicked("⚙️ 设置")
    def show_settings(self, sender):
        """显示设置选项"""
        # 创建设置子菜单
        settings_menu = rumps.MenuItem("⚙️ 设置")
        settings_menu.add(rumps.MenuItem("🌐 切换到云服务器", callback=self.switch_to_cloud))
        settings_menu.add(rumps.MenuItem("🏠 切换到本地服务器", callback=self.switch_to_local))
        settings_menu.add(rumps.MenuItem("🔄 重置应用", callback=self.reset_app))
        
        # 显示当前设置
        current_server = "本地服务器" if "localhost" in self.server_url else "云服务器"
        message = f"""⚙️ RemoteSSL 设置

📡 当前服务器: {current_server}
🌐 服务器地址: {self.server_url}

🔧 可用选项:
• 切换服务器地址
• 重置应用设置
• 清理临时数据

💡 提示: 切换服务器后需要重新生成凭据"""

        rumps.alert(
            title="⚙️ 设置选项",
            message=message,
            ok="确定"
        )
    
    def switch_to_cloud(self, sender):
        """切换到云服务器"""
        self.server_url = "https://cmd.nukienx.com"
        self.last_credentials = None
        
        rumps.notification(
            title="RemoteSSL",
            subtitle="已切换到云服务器",
            message="https://cmd.nukienx.com"
        )
        
        print(f"🌐 已切换到云服务器: {self.server_url}")
    
    def switch_to_local(self, sender):
        """切换到本地服务器"""
        self.server_url = "http://localhost:9000"
        self.last_credentials = None
        
        rumps.notification(
            title="RemoteSSL",
            subtitle="已切换到本地服务器", 
            message="http://localhost:9000"
        )
        
        print(f"🏠 已切换到本地服务器: {self.server_url}")
    
    def reset_app(self, sender):
        """重置应用"""
        self.last_credentials = None
        
        # 清理临时文件
        temp_files = ["/tmp/remotessl_qr.png"]
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    print(f"🗑️ 已清理临时文件: {temp_file}")
            except:
                pass
        
        rumps.notification(
            title="RemoteSSL",
            subtitle="应用已重置",
            message="所有设置已恢复默认"
        )
        
        print("🔄 应用已重置")
    
    @rumps.clicked("❓ 关于")
    def about(self, sender):
        """关于信息"""
        message = """🔗 RemoteSSL 美化版 v2.0

🌟 全新特性:
• 🎨 美观现代的界面设计
• 📱 完美的移动端响应式支持
• 💫 流畅的用户交互体验
• 📊 实时连接状态显示
• 🔒 更安全的连接机制

🚀 技术特性:
• WebSocket加密传输
• 渐变色彩界面设计
• 毛玻璃效果背景
• 自适应终端大小
• 多设备同步支持

📱 支持平台:
• macOS 桌面端
• iOS Safari 浏览器
• Android Chrome 浏览器
• Windows/Linux 桌面浏览器

🌐 服务器支持:
• 本地开发服务器
• 云端生产服务器
• 自定义部署服务器

👨‍💻 开发: Claude Code Assistant
📧 技术支持: 美化版RemoteSSL团队"""
        
        rumps.alert(
            title="关于 RemoteSSL 美化版",
            message=message,
            ok="确定"
        )
    
    @rumps.clicked("❌ 退出")
    def quit_app(self, sender):
        """退出应用"""
        print("👋 退出 RemoteSSL 美化版")
        rumps.quit_application()

def main():
    """主函数"""
    print("🚀 RemoteSSL 美化版启动中...")
    print("=" * 60)
    
    # 检查美化版服务器连接
    try:
        print("🔍 检查美化版服务器连接...")
        response = requests.get("http://localhost:9000/api/status", timeout=5)
        print(f"✅ 美化版服务器连接正常 (状态码: {response.status_code})")
        print(f"🎨 美化版界面已准备就绪")
    except Exception as e:
        print(f"⚠️  美化版服务器连接测试失败: {e}")
        print("🔄 应用仍将启动，请稍后重试连接")
    
    # 检查Python版本和依赖
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"🐍 Python版本: {python_version}")
    
    try:
        import rumps, requests, qrcode
        print("✅ 核心依赖检查通过")
    except ImportError as e:
        print(f"❌ 依赖缺失: {e}")
        print("📦 请安装: pip3 install rumps requests qrcode[pil]")
        return False
    
    print("🎯 创建美化版应用...")
    
    # 创建并启动应用
    app = BeautifulRemoteSSLApp()
    
    print("🔔 显示启动通知...")
    
    # 显示启动通知
    try:
        rumps.notification(
            title="🔗 RemoteSSL 美化版",
            subtitle="应用已成功启动！",
            message="🎨 全新界面体验，请在菜单栏找到 🔗 图标"
        )
    except Exception as e:
        print(f"⚠️  通知显示失败: {e}")
    
    print("✨ 美化版应用启动完成!")
    print("📍 请在菜单栏找到 🔗 图标")
    print("🎨 点击图标体验全新美化版RemoteSSL")
    print("=" * 60)
    
    # 启动应用事件循环
    try:
        app.run()
    except KeyboardInterrupt:
        print("\\n👋 用户手动退出")
    except Exception as e:
        print(f"❌ 应用运行时错误: {e}")
        return False
    
    print("👋 RemoteSSL 美化版已退出")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("❌ 美化版应用启动失败")
        sys.exit(1)
    else:
        print("✅ 美化版应用正常退出")
        sys.exit(0)