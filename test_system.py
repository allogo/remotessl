#!/usr/bin/env python3
"""
RemoteSSL 系统测试脚本
测试各个组件的功能和连接
"""

import asyncio
import websockets
import json
import subprocess
import time
import requests
import sys
import os
from typing import Dict, Any

class SystemTester:
    def __init__(self, relay_url: str = "http://localhost:8000"):
        self.relay_url = relay_url
        self.ws_url = relay_url.replace("http://", "ws://").replace("https://", "wss://")
        self.test_results: Dict[str, bool] = {}
        
    async def test_relay_server_api(self):
        """测试 Relay 服务器 API"""
        print("🧪 测试 Relay 服务器 API...")
        
        try:
            # 测试状态接口
            response = requests.get(f"{self.relay_url}/api/status", timeout=10)
            assert response.status_code == 200
            status_data = response.json()
            assert "agents_online" in status_data
            
            # 测试凭据生成
            response = requests.get(f"{self.relay_url}/api/generate_credentials", timeout=10)
            assert response.status_code == 200
            creds_data = response.json()
            assert "agent_id" in creds_data
            assert "password" in creds_data
            
            print("✅ Relay 服务器 API 测试通过")
            self.test_results["relay_api"] = True
            return creds_data
            
        except Exception as e:
            print(f"❌ Relay 服务器 API 测试失败: {e}")
            self.test_results["relay_api"] = False
            return None
            
    async def test_websocket_connection(self, agent_id: str, password: str):
        """测试 WebSocket 连接"""
        print("🧪 测试 WebSocket 连接...")
        
        try:
            # 测试 Agent 连接
            agent_url = f"{self.ws_url}/agent/{agent_id}"
            
            async with websockets.connect(agent_url) as websocket:
                # 发送认证
                auth_message = {
                    "type": "auth",
                    "password": password
                }
                await websocket.send(json.dumps(auth_message))
                
                # 接收响应
                response = await asyncio.wait_for(websocket.recv(), timeout=10)
                data = json.loads(response)
                
                assert data.get("type") == "connected"
                
                print("✅ Agent WebSocket 连接测试通过")
                self.test_results["agent_websocket"] = True
                
                # 测试客户端连接
                await self.test_client_connection(agent_id, password)
                
        except Exception as e:
            print(f"❌ WebSocket 连接测试失败: {e}")
            self.test_results["agent_websocket"] = False
            
    async def test_client_connection(self, agent_id: str, password: str):
        """测试客户端连接"""
        print("🧪 测试客户端 WebSocket 连接...")
        
        try:
            client_url = f"{self.ws_url}/client/{agent_id}"
            
            async with websockets.connect(client_url) as websocket:
                # 发送认证
                auth_message = {
                    "type": "auth",
                    "password": password
                }
                await websocket.send(json.dumps(auth_message))
                
                # 接收响应
                response = await asyncio.wait_for(websocket.recv(), timeout=10)
                data = json.loads(response)
                
                assert data.get("type") == "connected"
                
                print("✅ 客户端 WebSocket 连接测试通过")
                self.test_results["client_websocket"] = True
                
        except Exception as e:
            print(f"❌ 客户端 WebSocket 连接测试失败: {e}")
            self.test_results["client_websocket"] = False
            
    def test_web_interface(self):
        """测试 Web 界面"""
        print("🧪 测试 Web 界面...")
        
        try:
            response = requests.get(self.relay_url, timeout=10)
            assert response.status_code == 200
            assert "RemoteSSL Terminal" in response.text
            assert "xterm.js" in response.text
            
            print("✅ Web 界面测试通过")
            self.test_results["web_interface"] = True
            
        except Exception as e:
            print(f"❌ Web 界面测试失败: {e}")
            self.test_results["web_interface"] = False
            
    def test_mac_agent(self, agent_id: str, password: str):
        """测试 Mac Agent"""
        print("🧪 测试 Mac Agent...")
        
        try:
            # 检查 Agent 脚本是否存在
            agent_script = os.path.join(os.path.dirname(__file__), "mac_agent", "agent.py")
            if not os.path.exists(agent_script):
                raise FileNotFoundError(f"Agent script not found: {agent_script}")
                
            # 启动 Agent（测试模式，快速退出）
            cmd = [
                sys.executable, 
                agent_script,
                "--relay-url", self.ws_url,
                "--agent-id", agent_id,
                "--password", password
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待一段时间让 Agent 启动
            time.sleep(5)
            
            # 检查进程是否还在运行
            if process.poll() is None:
                # 进程正在运行，终止它
                process.terminate()
                process.wait(timeout=5)
                print("✅ Mac Agent 测试通过（进程启动成功）")
                self.test_results["mac_agent"] = True
            else:
                # 进程已退出，检查错误
                stdout, stderr = process.communicate()
                print(f"❌ Mac Agent 测试失败: {stderr}")
                self.test_results["mac_agent"] = False
                
        except Exception as e:
            print(f"❌ Mac Agent 测试失败: {e}")
            self.test_results["mac_agent"] = False
            
    def check_system_requirements(self):
        """检查系统要求"""
        print("🧪 检查系统要求...")
        
        requirements = {
            "python": "python3 --version",
            "pip": "pip3 --version", 
            "curl": "curl --version"
        }
        
        all_ok = True
        
        for name, cmd in requirements.items():
            try:
                result = subprocess.run(
                    cmd.split(),
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    print(f"✅ {name}: 已安装")
                else:
                    print(f"❌ {name}: 未找到")
                    all_ok = False
            except Exception as e:
                print(f"❌ {name}: 检查失败 - {e}")
                all_ok = False
                
        self.test_results["system_requirements"] = all_ok
        
    def generate_test_report(self):
        """生成测试报告"""
        print("\n" + "="*50)
        print("📊 RemoteSSL 系统测试报告")
        print("="*50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(self.test_results.values())
        
        for test_name, result in self.test_results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
            
        print("-" * 50)
        print(f"总计: {passed_tests}/{total_tests} 测试通过")
        
        if passed_tests == total_tests:
            print("🎉 所有测试通过！系统运行正常")
            return True
        else:
            print("⚠️  部分测试失败，请检查系统配置")
            return False
            
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始 RemoteSSL 系统测试...")
        print("="*50)
        
        # 检查系统要求
        self.check_system_requirements()
        
        # 测试 Relay 服务器
        creds = await self.test_relay_server_api()
        if not creds:
            print("❌ 无法获取测试凭据，跳过其他测试")
            return self.generate_test_report()
            
        # 测试 Web 界面
        self.test_web_interface()
        
        # 测试 WebSocket 连接
        await self.test_websocket_connection(creds["agent_id"], creds["password"])
        
        # 测试 Mac Agent
        self.test_mac_agent(creds["agent_id"], creds["password"])
        
        # 生成测试报告
        return self.generate_test_report()

async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RemoteSSL System Tester')
    parser.add_argument('--relay-url', default='http://localhost:8000',
                       help='Relay server URL')
    
    args = parser.parse_args()
    
    tester = SystemTester(args.relay_url)
    success = await tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())