from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import json
import asyncio
import uuid
import hashlib
import secrets
from typing import Dict, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="RemoteSSL Relay Server")

# 存储连接的数据结构
class Connection:
    def __init__(self, websocket: WebSocket, agent_id: str, password: str):
        self.websocket = websocket
        self.agent_id = agent_id
        self.password = password
        self.clients: Dict[str, WebSocket] = {}

# 全局连接管理
agents: Dict[str, Connection] = {}  # agent_id -> Connection
clients: Dict[str, tuple] = {}  # client_id -> (agent_id, websocket)

def generate_agent_credentials():
    """生成 Agent ID 和密码"""
    agent_id = str(uuid.uuid4())[:8]
    password = secrets.token_urlsafe(16)
    return agent_id, password

@app.websocket("/agent/{agent_id}")
async def agent_endpoint(websocket: WebSocket, agent_id: str):
    """Mac Agent 连接端点"""
    await websocket.accept()
    logger.info(f"Agent {agent_id} attempting to connect")
    
    try:
        # 接收认证信息
        auth_data = await websocket.receive_json()
        provided_password = auth_data.get("password")
        
        if not provided_password:
            await websocket.send_json({"type": "error", "message": "Password required"})
            await websocket.close()
            return
            
        # 存储 Agent 连接
        agents[agent_id] = Connection(websocket, agent_id, provided_password)
        logger.info(f"Agent {agent_id} connected successfully")
        
        await websocket.send_json({
            "type": "connected", 
            "agent_id": agent_id,
            "message": "Agent registered successfully"
        })
        
        # 保持连接并处理消息
        while True:
            try:
                data = await websocket.receive_json()
                message_type = data.get("type")
                
                if message_type == "terminal_output":
                    # 转发终端输出给客户端
                    client_id = data.get("client_id")
                    if client_id and client_id in clients:
                        _, client_ws = clients[client_id]
                        await client_ws.send_json(data)
                        
                elif message_type == "heartbeat":
                    await websocket.send_json({"type": "heartbeat_ack"})
                    
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        logger.error(f"Agent {agent_id} error: {e}")
    finally:
        # 清理连接
        if agent_id in agents:
            del agents[agent_id]
        logger.info(f"Agent {agent_id} disconnected")

@app.websocket("/client/{agent_id}")
async def client_endpoint(websocket: WebSocket, agent_id: str):
    """客户端连接端点"""
    await websocket.accept()
    client_id = str(uuid.uuid4())
    logger.info(f"Client {client_id} attempting to connect to agent {agent_id}")
    
    try:
        # 检查 Agent 是否在线
        if agent_id not in agents:
            await websocket.send_json({
                "type": "error", 
                "message": f"Agent {agent_id} is not online"
            })
            await websocket.close()
            return
            
        # 接收认证信息
        auth_data = await websocket.receive_json()
        provided_password = auth_data.get("password")
        
        agent_conn = agents[agent_id]
        if provided_password != agent_conn.password:
            await websocket.send_json({
                "type": "error", 
                "message": "Invalid password"
            })
            await websocket.close()
            return
            
        # 注册客户端
        clients[client_id] = (agent_id, websocket)
        agent_conn.clients[client_id] = websocket
        
        logger.info(f"Client {client_id} connected to agent {agent_id}")
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to agent successfully",
            "client_id": client_id
        })
        
        # 通知 Agent 有新客户端连接
        await agent_conn.websocket.send_json({
            "type": "client_connected",
            "client_id": client_id
        })
        
        # 处理客户端消息
        while True:
            try:
                data = await websocket.receive_json()
                message_type = data.get("type")
                
                if message_type == "terminal_input":
                    # 转发客户端输入给 Agent
                    data["client_id"] = client_id
                    await agent_conn.websocket.send_json(data)
                    
                elif message_type == "resize":
                    # 转发终端大小调整
                    data["client_id"] = client_id
                    await agent_conn.websocket.send_json(data)
                    
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        logger.error(f"Client {client_id} error: {e}")
    finally:
        # 清理连接
        if client_id in clients:
            agent_id_cleanup, _ = clients[client_id]
            del clients[client_id]
            
            # 从 Agent 的客户端列表中移除
            if agent_id_cleanup in agents:
                agent_conn = agents[agent_id_cleanup]
                if client_id in agent_conn.clients:
                    del agent_conn.clients[client_id]
                    
                # 通知 Agent 客户端断开
                try:
                    await agent_conn.websocket.send_json({
                        "type": "client_disconnected",
                        "client_id": client_id
                    })
                except:
                    pass
                    
        logger.info(f"Client {client_id} disconnected")

@app.get("/")
async def get_web_client():
    """返回 Web 客户端页面"""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>RemoteSSL Terminal</title>
        <script src="https://cdn.jsdelivr.net/npm/xterm@5.3.0/lib/xterm.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/xterm-addon-fit@0.8.0/lib/xterm-addon-fit.js"></script>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/xterm@5.3.0/css/xterm.css" />
        <style>
            body { 
                margin: 0; 
                padding: 20px; 
                font-family: Arial, sans-serif;
                background: #1e1e1e;
                color: #fff;
            }
            .container { max-width: 1200px; margin: 0 auto; }
            .connect-form { 
                background: #2d2d2d; 
                padding: 20px; 
                border-radius: 8px; 
                margin-bottom: 20px; 
            }
            .connect-form input { 
                padding: 8px; 
                margin: 5px; 
                border: 1px solid #555; 
                border-radius: 4px;
                background: #1e1e1e;
                color: #fff;
            }
            .connect-form button { 
                padding: 8px 16px; 
                background: #007acc; 
                color: white; 
                border: none; 
                border-radius: 4px; 
                cursor: pointer; 
            }
            .connect-form button:hover { background: #005a9e; }
            #terminal { 
                background: #000; 
                border-radius: 8px; 
                padding: 10px; 
                display: none; 
            }
            .status { 
                padding: 10px; 
                margin: 10px 0; 
                border-radius: 4px; 
            }
            .status.success { background: #4caf50; }
            .status.error { background: #f44336; }
            .status.info { background: #2196f3; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔗 RemoteSSL Terminal</h1>
            
            <div class="connect-form">
                <h3>连接到远程 Mac</h3>
                <input type="text" id="agentId" placeholder="Agent ID" />
                <input type="password" id="password" placeholder="Password" />
                <button onclick="connect()">连接</button>
                <button onclick="disconnect()">断开</button>
            </div>
            
            <div id="status"></div>
            <div id="terminal"></div>
        </div>
        
        <script>
            const terminal = new Terminal({
                theme: {
                    background: '#000000',
                    foreground: '#ffffff'
                }
            });
            const fitAddon = new FitAddon.FitAddon();
            terminal.loadAddon(fitAddon);
            
            let ws = null;
            let connected = false;
            
            function showStatus(message, type = 'info') {
                const statusDiv = document.getElementById('status');
                statusDiv.innerHTML = `<div class="status ${type}">${message}</div>`;
            }
            
            function connect() {
                const agentId = document.getElementById('agentId').value;
                const password = document.getElementById('password').value;
                
                if (!agentId || !password) {
                    showStatus('请输入 Agent ID 和密码', 'error');
                    return;
                }
                
                const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${protocol}//${location.host}/client/${agentId}`;
                
                ws = new WebSocket(wsUrl);
                
                ws.onopen = () => {
                    showStatus('正在认证...', 'info');
                    ws.send(JSON.stringify({
                        type: 'auth',
                        password: password
                    }));
                };
                
                ws.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    
                    if (data.type === 'connected') {
                        connected = true;
                        showStatus('连接成功！', 'success');
                        document.getElementById('terminal').style.display = 'block';
                        terminal.open(document.getElementById('terminal'));
                        fitAddon.fit();
                        terminal.focus();
                        
                    } else if (data.type === 'error') {
                        showStatus(`连接失败: ${data.message}`, 'error');
                        
                    } else if (data.type === 'terminal_output') {
                        terminal.write(data.data);
                    }
                };
                
                ws.onclose = () => {
                    connected = false;
                    showStatus('连接已断开', 'info');
                    document.getElementById('terminal').style.display = 'none';
                };
                
                ws.onerror = (error) => {
                    showStatus('连接错误', 'error');
                    console.error('WebSocket error:', error);
                };
                
                terminal.onData((data) => {
                    if (connected && ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({
                            type: 'terminal_input',
                            data: data
                        }));
                    }
                });
                
                terminal.onResize(({ cols, rows }) => {
                    if (connected && ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({
                            type: 'resize',
                            cols: cols,
                            rows: rows
                        }));
                    }
                });
            }
            
            function disconnect() {
                if (ws) {
                    ws.close();
                }
                connected = false;
                document.getElementById('terminal').style.display = 'none';
                showStatus('已断开连接', 'info');
            }
            
            // 窗口大小改变时调整终端
            window.addEventListener('resize', () => {
                if (connected) {
                    fitAddon.fit();
                }
            });
        </script>
    </body>
    </html>
    """)

@app.get("/api/status")
async def get_status():
    """获取系统状态"""
    return {
        "agents_online": len(agents),
        "clients_connected": len(clients),
        "agents": list(agents.keys())
    }

@app.get("/api/generate_credentials")
async def generate_credentials():
    """生成新的 Agent 凭据"""
    agent_id, password = generate_agent_credentials()
    return {
        "agent_id": agent_id,
        "password": password
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")