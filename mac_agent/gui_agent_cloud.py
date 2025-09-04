#!/usr/bin/env python3
"""
RemoteSSL Mac Agent GUI
带菜单栏图标的友好界面
"""

import rumps
import threading
import asyncio
import json
import requests
import qrcode
import io
import base64
from PIL import Image
import os
import subprocess
import webbrowser
from agent import MacAgent

class RemoteSSLApp(rumps.App):
    def __init__(self):
        super(RemoteSSLApp, self).__init__(
            "🔗 RemoteSSL", 
            title="🔗",
            template=True
        )
        
        # 初始化状态
        self.agent = None
        self.agent_thread = None
        self.running = False
        self.relay_url = "wss://cmd.nukienx.com"
        self.agent_id = None
        self.password = None
        
        # 菜单项
        self.menu = [
            "连接状态: 未连接",
            None,  # 分割线
            "配置",
            "生成新凭据",
            "显示连接信息",
            "显示二维码",
            None,
            "启动连接",
            "断开连接", 
            None,
            "打开 Web 客户端",
            "查看日志",
            None,
            "关于",
            "退出"
        ]
        
        # 设置初始状态
        self.menu["断开连接"].set_callback(None)  # 初始禁用
        
    @rumps.clicked("配置")
    def configure(self, sender):
        """配置连接参数"""
        # 获取当前配置
        current_relay = self.relay_url
        
        # 显示配置对话框
        relay_url = rumps.Window(
            message="请输入 Relay 服务器地址:",
            title="配置 RemoteSSL",
            default_text=current_relay,
            ok="确定",
            cancel="取消",
            dimensions=(400, 120)
        ).run()
        
        if relay_url.clicked:
            self.relay_url = relay_url.text
            rumps.notification(
                title="RemoteSSL",
                subtitle="配置已更新",
                message=f"服务器: {self.relay_url}"
            )
    
    @rumps.clicked("生成新凭据")
    def generate_credentials(self, sender):
        """从服务器生成新的连接凭据"""
        try:
            # 转换 WebSocket URL 为 HTTP
            http_url = self.relay_url.replace("ws://", "http://").replace("wss://", "https://")
            
            # 请求新凭据
            response = requests.get(f"{http_url}/api/generate_credentials", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            self.agent_id = data["agent_id"]
            self.password = data["password"]
            
            rumps.notification(
                title="RemoteSSL - 新凭据已生成",
                subtitle=f"Agent ID: {self.agent_id}",
                message=f"密码: {self.password}"
            )
            
            # 更新菜单显示
            self.update_connection_info()
            
        except Exception as e:
            rumps.alert(
                title="生成凭据失败",
                message=f"无法连接到服务器: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("显示连接信息")
    def show_connection_info(self, sender):
        """显示当前连接信息"""
        if self.agent_id and self.password:
            message = f"""Agent ID: {self.agent_id}
密码: {self.password}
服务器: {self.relay_url}

Web 客户端地址:
{self.relay_url.replace("ws://", "http://").replace("wss://", "https://")}"""
            
            rumps.alert(
                title="RemoteSSL 连接信息",
                message=message,
                ok="确定"
            )
        else:
            rumps.alert(
                title="无连接信息",
                message="请先生成连接凭据",
                ok="确定"
            )
    
    @rumps.clicked("显示二维码")
    def show_qr_code(self, sender):
        """生成并显示二维码"""
        if not (self.agent_id and self.password):
            rumps.alert(
                title="无法生成二维码",
                message="请先生成连接凭据",
                ok="确定"
            )
            return
            
        try:
            # 创建连接信息
            connection_info = {
                "agent_id": self.agent_id,
                "password": self.password,
                "relay_url": self.relay_url
            }
            
            # 生成二维码
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(json.dumps(connection_info))
            qr.make(fit=True)
            
            # 保存到临时文件
            img = qr.make_image(fill_color="black", back_color="white")
            temp_file = "/tmp/remotessl_qr.png"
            img.save(temp_file)
            
            # 使用系统预览打开
            subprocess.run(["open", temp_file])
            
            rumps.notification(
                title="RemoteSSL",
                subtitle="二维码已生成",
                message="请使用 iOS 客户端扫描二维码连接"
            )
            
        except Exception as e:
            rumps.alert(
                title="生成二维码失败",
                message=f"错误: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("启动连接")
    def start_connection(self, sender):
        """启动 Agent 连接"""
        if not (self.agent_id and self.password):
            rumps.alert(
                title="缺少连接信息",
                message="请先生成连接凭据",
                ok="确定"
            )
            return
            
        if self.running:
            rumps.alert(
                title="已在运行",
                message="Agent 已经在运行中",
                ok="确定"
            )
            return
            
        try:
            # 创建 Agent 实例
            self.agent = MacAgent(self.relay_url, self.agent_id, self.password)
            
            # 在后台线程运行
            self.agent_thread = threading.Thread(target=self.run_agent)
            self.agent_thread.daemon = True
            self.agent_thread.start()
            
            self.running = True
            self.update_menu_state()
            
            rumps.notification(
                title="RemoteSSL",
                subtitle="连接已启动",
                message=f"Agent ID: {self.agent_id}"
            )
            
        except Exception as e:
            rumps.alert(
                title="启动失败",
                message=f"无法启动连接: {str(e)}",
                ok="确定"
            )
    
    def run_agent(self):
        """在后台运行 Agent"""
        try:
            # 创建新的事件循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # 运行 Agent
            loop.run_until_complete(self.agent.run())
            
        except Exception as e:
            print(f"Agent 运行错误: {e}")
            
        finally:
            self.running = False
            self.update_menu_state()
            
            # 发送断开通知
            rumps.notification(
                title="RemoteSSL",
                subtitle="连接已断开",
                message="Agent 连接已停止"
            )
    
    @rumps.clicked("断开连接")
    def stop_connection(self, sender):
        """停止 Agent 连接"""
        if not self.running:
            return
            
        try:
            if self.agent:
                # 创建临时事件循环来运行断开操作
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.agent.disconnect())
                loop.close()
                
            self.running = False
            self.agent = None
            self.update_menu_state()
            
            rumps.notification(
                title="RemoteSSL",
                subtitle="连接已断开",
                message="Agent 已停止运行"
            )
            
        except Exception as e:
            rumps.alert(
                title="断开失败",
                message=f"断开连接时出错: {str(e)}",
                ok="确定"
            )
    
    @rumps.clicked("打开 Web 客户端")
    def open_web_client(self, sender):
        """打开 Web 客户端"""
        web_url = self.relay_url.replace("ws://", "http://").replace("wss://", "https://")
        webbrowser.open(web_url)
    
    @rumps.clicked("查看日志")
    def show_logs(self, sender):
        """显示日志信息"""
        # 这里可以显示 Agent 的运行日志
        log_message = f"""RemoteSSL Agent 状态:

连接状态: {'已连接' if self.running else '未连接'}
服务器地址: {self.relay_url}
Agent ID: {self.agent_id or '未设置'}
密码: {self.password or '未设置'}

最近活动:
- Agent 正在{'运行' if self.running else '停止'}中"""
        
        rumps.alert(
            title="RemoteSSL 日志",
            message=log_message,
            ok="确定"
        )
    
    @rumps.clicked("关于")
    def about(self, sender):
        """显示关于信息"""
        about_message = """RemoteSSL Mac Agent v1.0

🔗 远程终端穿透系统
- 安全的内网穿透
- 6位数字密码认证  
- 支持 Web 和 iOS 客户端
- 菜单栏常驻运行

开发: Claude Code Assistant"""
        
        rumps.alert(
            title="关于 RemoteSSL",
            message=about_message,
            ok="确定"
        )
    
    def update_connection_info(self):
        """更新连接信息显示"""
        if self.agent_id and self.password:
            info = f"Agent ID: {self.agent_id} | 密码: {self.password}"
        else:
            info = "未配置连接信息"
        
        # 由于 rumps 限制，这里暂时用通知显示
        pass
    
    def update_menu_state(self):
        """更新菜单状态"""
        if self.running:
            self.menu["连接状态: 未连接"].title = "连接状态: 已连接 ✅"
            self.menu["启动连接"].set_callback(None)  # 禁用
            self.menu["断开连接"].set_callback(self.stop_connection)  # 启用
            self.title = "🔗✅"
        else:
            self.menu["连接状态: 未连接"].title = "连接状态: 未连接 ❌"
            self.menu["启动连接"].set_callback(self.start_connection)  # 启用
            self.menu["断开连接"].set_callback(None)  # 禁用
            self.title = "🔗"

def main():
    """主函数"""
    # 检查依赖
    try:
        import rumps
        import qrcode
        from PIL import Image
    except ImportError as e:
        print(f"缺少依赖库: {e}")
        print("请安装依赖: pip3 install rumps qrcode pillow")
        return
    
    # 创建并运行应用
    app = RemoteSSLApp()
    
    print("RemoteSSL Mac Agent GUI 启动中...")
    print("请在菜单栏中找到 🔗 图标")
    
    app.run()

if __name__ == "__main__":
    main()