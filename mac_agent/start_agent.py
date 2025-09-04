#!/usr/bin/env python3
import asyncio
import requests
import json
import sys
import os
import qrcode
from io import StringIO
from agent import MacAgent

def get_relay_credentials(relay_url: str):
    """从 Relay 服务器获取新的凭据"""
    try:
        # 去掉 ws:// 前缀，改为 http://
        http_url = relay_url.replace('ws://', 'http://').replace('wss://', 'https://')
        response = requests.get(f"{http_url}/api/generate_credentials", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Failed to get credentials from relay server: {e}")
        return None

def generate_qr_code(agent_id: str, password: str, relay_url: str):
    """生成连接信息的二维码"""
    connection_info = {
        "agent_id": agent_id,
        "password": password,
        "relay_url": relay_url
    }
    
    qr_data = json.dumps(connection_info)
    
    try:
        # 生成二维码
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # 生成字符画二维码
        qr_ascii = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=1,
            border=1,
        )
        qr_ascii.add_data(qr_data)
        qr_ascii.make(fit=True)
        
        # 打印字符画二维码
        print("\n" + "="*50)
        print("📱 扫描二维码连接 (iOS App)")
        print("="*50)
        
        f = StringIO()
        qr_ascii.print_ascii(out=f)
        print(f.getvalue())
        
    except ImportError:
        print("qrcode library not installed. Install with: pip install qrcode[pil]")
    except Exception as e:
        print(f"Error generating QR code: {e}")

def print_connection_info(agent_id: str, password: str, relay_url: str):
    """打印连接信息"""
    print("\n" + "="*60)
    print("🔗 RemoteSSL Agent 启动成功!")
    print("="*60)
    print(f"Agent ID: {agent_id}")
    print(f"Password: {password}")
    print(f"Relay Server: {relay_url}")
    print("-"*60)
    print("💻 Web 客户端访问:")
    web_url = relay_url.replace('ws://', 'http://').replace('wss://', 'https://')
    print(f"   {web_url}")
    print("-"*60)
    print("📱 iOS App 连接信息:")
    print(f"   Server: {relay_url}")
    print(f"   Agent ID: {agent_id}")  
    print(f"   Password: {password}")
    print("="*60)

async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RemoteSSL Mac Agent Launcher')
    parser.add_argument('--relay-url', default='ws://localhost:8000',
                       help='Relay server WebSocket URL')
    parser.add_argument('--agent-id', help='Agent ID (if not provided, will generate new credentials)')
    parser.add_argument('--password', help='Agent password')
    parser.add_argument('--generate-qr', action='store_true', help='Generate QR code for connection')
    
    args = parser.parse_args()
    
    # 如果没有提供 agent_id，从服务器获取新凭据
    if not args.agent_id or not args.password:
        print("🔄 Generating new credentials from relay server...")
        credentials = get_relay_credentials(args.relay_url)
        if not credentials:
            print("❌ Failed to get credentials. Please check if relay server is running.")
            sys.exit(1)
            
        agent_id = credentials['agent_id']
        password = credentials['password']
        print(f"✅ Generated new credentials: {agent_id}")
    else:
        agent_id = args.agent_id
        password = args.password
    
    # 打印连接信息
    print_connection_info(agent_id, password, args.relay_url)
    
    # 生成二维码
    if args.generate_qr:
        generate_qr_code(agent_id, password, args.relay_url)
    
    # 创建并启动 Agent
    agent = MacAgent(args.relay_url, agent_id, password)
    
    print(f"\n🚀 Starting agent connection...")
    print("Press Ctrl+C to stop")
    
    try:
        await agent.run()
    except KeyboardInterrupt:
        print("\n👋 Agent stopped by user")
    except Exception as e:
        print(f"\n❌ Agent error: {e}")

if __name__ == "__main__":
    asyncio.run(main())