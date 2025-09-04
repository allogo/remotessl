import asyncio
import websockets
import json
import pty
import os
import subprocess
import threading
import select
import termios
import struct
import fcntl
import signal
import sys
import queue
from typing import Dict, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TerminalSession:
    def __init__(self, client_id: str, cols: int = 80, rows: int = 24):
        self.client_id = client_id
        self.cols = cols
        self.rows = rows
        self.master_fd = None
        self.slave_fd = None
        self.process = None
        self.thread = None
        self.running = False
        
    def start(self, on_output_callback):
        """启动终端会话"""
        self.master_fd, self.slave_fd = pty.openpty()
        
        # 设置终端大小
        self.resize(self.cols, self.rows)
        
        # 启动 shell 进程
        env = os.environ.copy()
        env['TERM'] = 'xterm-256color'
        
        # 确保包含用户的完整PATH
        import pwd
        import subprocess as sp
        try:
            # 获取用户的完整环境变量
            user_info = pwd.getpwuid(os.getuid())
            home_dir = user_info.pw_dir
            
            # 运行用户shell来获取完整的环境变量
            result = sp.run(['/bin/bash', '-l', '-c', 'env'], 
                          capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                # 解析环境变量
                for line in result.stdout.strip().split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        env[key] = value
            
            # 确保HOME目录正确
            env['HOME'] = home_dir
            env['USER'] = user_info.pw_name
            env['SHELL'] = user_info.pw_shell
            
            logger.info(f"Environment loaded: PATH={env.get('PATH', 'NOT_SET')[:100]}...")
            
        except Exception as e:
            logger.warning(f"Failed to load user environment: {e}")
        
        self.process = subprocess.Popen(
            ['/bin/bash', '-l'],  # 使用 login shell
            stdin=self.slave_fd,
            stdout=self.slave_fd,
            stderr=self.slave_fd,
            env=env,
            preexec_fn=os.setsid
        )
        
        # 关闭 slave fd（子进程会使用它）
        os.close(self.slave_fd)
        
        # 启动输出读取线程
        self.running = True
        self.thread = threading.Thread(target=self._read_output, args=(on_output_callback,))
        self.thread.daemon = True
        self.thread.start()
        
        # 发送初始化命令以显示shell提示符和环境信息
        import time
        time.sleep(0.1)  # 等待shell启动
        self.write_input("clear\n")  # 清屏
        time.sleep(0.1)
        self.write_input("echo '🔗 RemoteSSL 远程终端已连接'\n")  # 欢迎信息
        time.sleep(0.1) 
        self.write_input("pwd\n")  # 显示当前目录
        time.sleep(0.1)
        self.write_input("history -n\n")  # 重新加载历史记录
        
        logger.info(f"Terminal session started for client {self.client_id}")
        
    def _read_output(self, on_output_callback):
        """读取终端输出"""
        try:
            while self.running:
                # 使用 select 检查是否有数据可读
                ready, _, _ = select.select([self.master_fd], [], [], 0.1)
                if ready:
                    try:
                        data = os.read(self.master_fd, 4096)
                        if data:
                            # 转为字符串并发送
                            output = data.decode('utf-8', errors='replace')
                            on_output_callback(self.client_id, output)
                        else:
                            break
                    except OSError:
                        break
        except Exception as e:
            logger.error(f"Error reading terminal output: {e}")
        finally:
            self.running = False
            
    def write_input(self, data: str):
        """写入用户输入"""
        if self.master_fd and self.running:
            try:
                os.write(self.master_fd, data.encode('utf-8'))
            except OSError as e:
                logger.error(f"Error writing to terminal: {e}")
                
    def resize(self, cols: int, rows: int):
        """调整终端大小"""
        self.cols = cols
        self.rows = rows
        if self.master_fd:
            try:
                # 设置终端窗口大小
                winsize = struct.pack('HHHH', rows, cols, 0, 0)
                fcntl.ioctl(self.master_fd, termios.TIOCSWINSZ, winsize)
                
                # 发送 SIGWINCH 信号给进程组
                if self.process:
                    os.killpg(os.getpgid(self.process.pid), signal.SIGWINCH)
            except OSError as e:
                logger.error(f"Error resizing terminal: {e}")
                
    def stop(self):
        """停止终端会话"""
        self.running = False
        
        if self.process:
            try:
                # 终止进程组
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                self.process.wait(timeout=5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try:
                    os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
                    self.process.wait(timeout=2)
                except (ProcessLookupError, subprocess.TimeoutExpired):
                    pass
                    
        if self.master_fd:
            try:
                os.close(self.master_fd)
            except OSError:
                pass
                
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2)
            
        logger.info(f"Terminal session stopped for client {self.client_id}")

class MacAgent:
    def __init__(self, relay_url: str, agent_id: str, password: str):
        self.relay_url = relay_url
        self.agent_id = agent_id
        self.password = password
        self.websocket = None
        self.terminal_sessions: Dict[str, TerminalSession] = {}
        self.running = False
        self.output_queue = queue.Queue()
        
    async def connect(self):
        """连接到 Relay 服务器"""
        try:
            # 构建 WebSocket URL
            ws_url = f"{self.relay_url}/agent/{self.agent_id}"
            
            logger.info(f"Connecting to relay server: {ws_url}")
            self.websocket = await websockets.connect(ws_url)
            
            # 发送认证信息
            auth_data = {
                "type": "auth",
                "password": self.password
            }
            await self.websocket.send(json.dumps(auth_data))
            
            # 等待连接确认
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if data.get("type") == "connected":
                logger.info("Successfully connected to relay server")
                self.running = True
                return True
            else:
                logger.error(f"Connection failed: {data.get('message')}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            return False
            
    async def disconnect(self):
        """断开连接"""
        self.running = False
        
        # 停止所有终端会话
        for session in self.terminal_sessions.values():
            session.stop()
        self.terminal_sessions.clear()
        
        if self.websocket:
            await self.websocket.close()
            
        logger.info("Disconnected from relay server")
        
    async def send_terminal_output(self, client_id: str, data: str):
        """发送终端输出到客户端"""
        if self.websocket and self.running:
            try:
                message = {
                    "type": "terminal_output",
                    "client_id": client_id,
                    "data": data
                }
                await self.websocket.send(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending terminal output: {e}")
                
    def handle_terminal_output(self, client_id: str, data: str):
        """处理终端输出回调"""
        # 将输出放入队列，由主循环处理
        if hasattr(self, 'output_queue'):
            try:
                self.output_queue.put_nowait((client_id, data))
            except:
                pass
            
    async def handle_message(self, message: dict):
        """处理来自 Relay 的消息"""
        message_type = message.get("type")
        client_id = message.get("client_id")
        
        if message_type == "client_connected":
            logger.info(f"New client connected: {client_id}")
            # 为新客户端创建终端会话
            session = TerminalSession(client_id)
            session.start(self.handle_terminal_output)
            self.terminal_sessions[client_id] = session
            
        elif message_type == "client_disconnected":
            logger.info(f"Client disconnected: {client_id}")
            # 停止并移除终端会话
            if client_id in self.terminal_sessions:
                session = self.terminal_sessions[client_id]
                session.stop()
                del self.terminal_sessions[client_id]
                
        elif message_type == "terminal_input":
            # 转发客户端输入到终端
            if client_id in self.terminal_sessions:
                data = message.get("data", "")
                session = self.terminal_sessions[client_id]
                session.write_input(data)
                
        elif message_type == "resize":
            # 调整终端大小
            if client_id in self.terminal_sessions:
                cols = message.get("cols", 80)
                rows = message.get("rows", 24)
                session = self.terminal_sessions[client_id]
                session.resize(cols, rows)
                
        elif message_type == "heartbeat":
            # 响应心跳
            await self.websocket.send(json.dumps({"type": "heartbeat_ack"}))
            
    async def run(self):
        """主运行循环"""
        if not await self.connect():
            return
            
        try:
            # 发送心跳任务
            heartbeat_task = asyncio.create_task(self.heartbeat_loop())
            
            # 消息处理循环
            while self.running:
                try:
                    # 处理输出队列
                    while not self.output_queue.empty():
                        try:
                            client_id, data = self.output_queue.get_nowait()
                            await self.send_terminal_output(client_id, data)
                        except queue.Empty:
                            break
                        except Exception as e:
                            logger.error(f"Error processing output queue: {e}")
                    
                    # 处理 WebSocket 消息
                    message = await asyncio.wait_for(
                        self.websocket.recv(), timeout=0.1
                    )
                    data = json.loads(message)
                    await self.handle_message(data)
                    
                except asyncio.TimeoutError:
                    continue
                except websockets.exceptions.ConnectionClosed:
                    logger.warning("Connection to relay server lost")
                    break
                except Exception as e:
                    logger.error(f"Error handling message: {e}")
                    
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        finally:
            await self.disconnect()
            heartbeat_task.cancel()
            
    async def heartbeat_loop(self):
        """心跳循环"""
        while self.running:
            try:
                await asyncio.sleep(30)  # 30秒心跳间隔
                if self.websocket and self.running:
                    await self.websocket.send(json.dumps({"type": "heartbeat"}))
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                break

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RemoteSSL Mac Agent')
    parser.add_argument('--relay-url', default='ws://localhost:8000', 
                       help='Relay server WebSocket URL')
    parser.add_argument('--agent-id', required=True, help='Agent ID')
    parser.add_argument('--password', required=True, help='Agent password')
    
    args = parser.parse_args()
    
    # 创建 Agent 实例
    agent = MacAgent(args.relay_url, args.agent_id, args.password)
    
    # 处理 Ctrl+C
    def signal_handler(sig, frame):
        logger.info("Shutting down agent...")
        asyncio.create_task(agent.disconnect())
        sys.exit(0)
        
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 运行 Agent
    logger.info(f"Starting Mac Agent - ID: {args.agent_id}")
    logger.info(f"Relay server: {args.relay_url}")
    
    try:
        asyncio.run(agent.run())
    except KeyboardInterrupt:
        logger.info("Agent stopped")

if __name__ == "__main__":
    main()