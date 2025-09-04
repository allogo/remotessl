#!/usr/bin/env python3
"""
RemoteSSL 美化版服务器
解决所有问题的完整版本
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import secrets
import logging
import uvicorn
from typing import Dict, Any
import json

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="RemoteSSL Beautiful Server")

# 存储连接
agents: Dict[str, Dict[str, Any]] = {}
clients: Dict[str, Dict[str, Any]] = {}

def generate_agent_credentials():
    """生成Agent凭据"""
    agent_id = secrets.token_hex(4)  # 8位十六进制
    password = str(secrets.randbelow(1000000)).zfill(6)  # 6位数字
    return agent_id, password

@app.get("/")
async def get_beautiful_web_client():
    """返回美化版 Web 客户端页面"""
    return HTMLResponse("""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔗 RemoteSSL 远程终端</title>
    <script src="https://cdn.jsdelivr.net/npm/xterm@5.3.0/lib/xterm.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/xterm-addon-fit@0.8.0/lib/xterm-addon-fit.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/xterm@5.3.0/css/xterm.css" />
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #fff;
            overflow: hidden;
        }

        .container {
            max-width: 100vw;
            height: 100vh;
            display: flex;
            flex-direction: column;
            position: relative;
        }

        .header {
            background: rgba(0, 0, 0, 0.2);
            backdrop-filter: blur(10px);
            padding: 1rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            flex-shrink: 0;
        }

        .logo {
            font-size: 1.5rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .status {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.9rem;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #ff4757;
            animation: pulse 2s infinite;
        }

        .status-dot.connected {
            background: #2ed573;
        }

        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }

        .main-content {
            flex: 1;
            display: flex;
            position: relative;
            overflow: hidden;
        }

        .connect-panel {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 2rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            min-width: 320px;
            text-align: center;
            z-index: 100;
        }

        .connect-panel.hidden {
            display: none;
        }

        .panel-title {
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            background: linear-gradient(45deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .input-group {
            margin-bottom: 1rem;
            text-align: left;
        }

        .input-label {
            display: block;
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
            opacity: 0.9;
        }

        .input-field {
            width: 100%;
            padding: 0.75rem;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            font-size: 1rem;
            transition: all 0.2s ease;
        }

        .input-field:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
            background: rgba(255, 255, 255, 0.15);
        }

        .input-field::placeholder {
            color: rgba(255, 255, 255, 0.5);
        }

        .connect-btn {
            width: 100%;
            padding: 0.75rem;
            background: linear-gradient(45deg, #667eea, #764ba2);
            border: none;
            border-radius: 8px;
            color: #fff;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            margin-top: 1rem;
        }

        .connect-btn:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 16px rgba(102, 126, 234, 0.4);
        }

        .connect-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }

        .terminal-container {
            flex: 1;
            background: #1a1a1a;
            border-radius: 12px;
            margin: 1rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            overflow: hidden;
            display: none;
            flex-direction: column;
        }

        .terminal-container.active {
            display: flex;
        }

        .terminal-header {
            background: #2d2d2d;
            padding: 0.75rem 1rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }

        .terminal-title {
            font-size: 0.9rem;
            opacity: 0.9;
        }

        .terminal-controls {
            display: flex;
            gap: 0.5rem;
        }

        .control-btn {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            border: none;
            cursor: pointer;
        }

        .control-btn.close { background: #ff5f57; }
        .control-btn.minimize { background: #ffbd2e; }
        .control-btn.maximize { background: #28ca42; }

        .terminal-body {
            flex: 1;
            padding: 1rem;
            background: #000;
        }

        .error-message {
            background: rgba(255, 71, 87, 0.1);
            border: 1px solid rgba(255, 71, 87, 0.2);
            color: #ff4757;
            padding: 0.75rem;
            border-radius: 8px;
            margin-top: 1rem;
            font-size: 0.9rem;
        }

        .loading {
            display: none;
            align-items: center;
            gap: 0.5rem;
            margin-top: 1rem;
            color: #667eea;
        }

        .loading.show {
            display: flex;
        }

        .loading-dots {
            display: flex;
            gap: 4px;
        }

        .loading-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #667eea;
            animation: loading-bounce 1.4s ease-in-out infinite both;
        }

        .loading-dot:nth-child(1) { animation-delay: -0.32s; }
        .loading-dot:nth-child(2) { animation-delay: -0.16s; }

        @keyframes loading-bounce {
            0%, 80%, 100% { 
                transform: scale(0);
                opacity: 0.5;
            } 
            40% { 
                transform: scale(1);
                opacity: 1;
            }
        }

        /* 移动端响应式 */
        @media (max-width: 768px) {
            .header {
                padding: 0.75rem;
            }

            .logo {
                font-size: 1.2rem;
            }

            .connect-panel {
                margin: 1rem;
                min-width: auto;
                width: calc(100% - 2rem);
                padding: 1.5rem;
            }

            .terminal-container {
                margin: 0.5rem;
                border-radius: 8px;
            }

            .terminal-body {
                padding: 0.5rem;
            }
        }

        @media (max-width: 480px) {
            .panel-title {
                font-size: 1.5rem;
            }

            .header {
                flex-direction: column;
                gap: 0.5rem;
                padding: 0.5rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">
                🔗 RemoteSSL
            </div>
            <div class="status">
                <div class="status-dot" id="statusDot"></div>
                <span id="statusText">离线</span>
            </div>
        </div>

        <div class="main-content">
            <!-- 连接面板 -->
            <div class="connect-panel" id="connectPanel">
                <div class="panel-title">远程终端连接</div>
                
                <div class="input-group">
                    <label class="input-label" for="agentId">Agent ID</label>
                    <input type="text" id="agentId" class="input-field" placeholder="请输入8位Agent ID" maxlength="8">
                </div>
                
                <div class="input-group">
                    <label class="input-label" for="password">密码</label>
                    <input type="password" id="password" class="input-field" placeholder="请输入6位数字密码" maxlength="6">
                </div>
                
                <button class="connect-btn" id="connectBtn" onclick="connect()">
                    连接终端
                </button>
                
                <div class="loading" id="loading">
                    <span>正在连接</span>
                    <div class="loading-dots">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                    </div>
                </div>
                
                <div id="errorMessage" class="error-message" style="display: none;"></div>
            </div>

            <!-- 终端容器 -->
            <div class="terminal-container" id="terminalContainer">
                <div class="terminal-header">
                    <div class="terminal-title" id="terminalTitle">远程终端 - 未连接</div>
                    <div class="terminal-controls">
                        <button class="control-btn close" onclick="disconnect()"></button>
                        <button class="control-btn minimize"></button>
                        <button class="control-btn maximize" onclick="toggleFullscreen()"></button>
                    </div>
                </div>
                <div class="terminal-body" id="terminalBody"></div>
            </div>
        </div>
    </div>

    <script>
        let websocket = null;
        let terminal = null;
        let fitAddon = null;
        let isConnected = false;

        // 页面加载时初始化
        document.addEventListener('DOMContentLoaded', function() {
            // 输入框事件监听
            document.getElementById('agentId').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    document.getElementById('password').focus();
                }
            });
            
            document.getElementById('password').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    connect();
                }
            });

            // 响应式处理
            handleResize();
            window.addEventListener('resize', handleResize);
        });

        function updateStatus(connected, text) {
            const statusDot = document.getElementById('statusDot');
            const statusText = document.getElementById('statusText');
            
            if (connected) {
                statusDot.classList.add('connected');
                statusText.textContent = text || '已连接';
            } else {
                statusDot.classList.remove('connected');
                statusText.textContent = text || '离线';
            }
        }

        function showError(message) {
            const errorEl = document.getElementById('errorMessage');
            errorEl.textContent = message;
            errorEl.style.display = 'block';
            setTimeout(() => {
                errorEl.style.display = 'none';
            }, 5000);
        }

        function showLoading(show) {
            document.getElementById('loading').classList.toggle('show', show);
        }

        async function connect() {
            const agentId = document.getElementById('agentId').value.trim();
            const password = document.getElementById('password').value.trim();
            
            if (!agentId || !password) {
                showError('请输入Agent ID和密码');
                return;
            }

            if (agentId.length !== 8) {
                showError('Agent ID必须是8位');
                return;
            }

            if (password.length !== 6 || !/^\d{6}$/.test(password)) {
                showError('密码必须是6位数字');
                return;
            }

            showLoading(true);
            document.getElementById('connectBtn').disabled = true;

            try {
                // 连接WebSocket
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${protocol}//${window.location.host}/client/${agentId}`;
                
                websocket = new WebSocket(wsUrl);
                
                websocket.onopen = function() {
                    console.log('WebSocket连接已建立');
                    
                    // 发送认证信息
                    websocket.send(JSON.stringify({
                        type: 'auth',
                        password: password
                    }));
                };
                
                websocket.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    console.log('收到消息:', data);
                    
                    if (data.type === 'connected') {
                        // 认证成功，初始化终端
                        initTerminal(agentId);
                        isConnected = true;
                        updateStatus(true, `已连接 - ${agentId}`);
                        
                        // 隐藏连接面板，显示终端
                        document.getElementById('connectPanel').classList.add('hidden');
                        document.getElementById('terminalContainer').classList.add('active');
                        
                        showLoading(false);
                        
                    } else if (data.type === 'error') {
                        showError(data.message || '连接失败');
                        websocket.close();
                        
                    } else if (data.type === 'terminal_output') {
                        // 显示终端输出
                        if (terminal && data.data) {
                            terminal.write(data.data);
                        }
                    }
                };
                
                websocket.onerror = function(error) {
                    console.error('WebSocket错误:', error);
                    showError('连接错误，请检查网络');
                    showLoading(false);
                    document.getElementById('connectBtn').disabled = false;
                };
                
                websocket.onclose = function(event) {
                    console.log('WebSocket连接已关闭:', event);
                    if (isConnected) {
                        showError('连接已断开');
                        disconnect();
                    } else {
                        showError('连接失败，请检查凭据');
                    }
                    showLoading(false);
                    document.getElementById('connectBtn').disabled = false;
                };
                
            } catch (error) {
                console.error('连接异常:', error);
                showError('连接异常: ' + error.message);
                showLoading(false);
                document.getElementById('connectBtn').disabled = false;
            }
        }

        function initTerminal(agentId) {
            // 初始化xterm.js终端
            terminal = new Terminal({
                theme: {
                    background: '#000000',
                    foreground: '#ffffff',
                    cursor: '#ffffff'
                },
                fontSize: 14,
                fontFamily: 'Monaco, Menlo, "DejaVu Sans Mono", "Lucida Console", monospace',
                cursorBlink: true,
                scrollback: 1000
            });

            fitAddon = new FitAddon.FitAddon();
            terminal.loadAddon(fitAddon);

            const terminalBody = document.getElementById('terminalBody');
            terminalBody.innerHTML = '';
            terminal.open(terminalBody);
            fitAddon.fit();

            // 监听终端输入
            terminal.onData(function(data) {
                if (websocket && websocket.readyState === WebSocket.OPEN) {
                    websocket.send(JSON.stringify({
                        type: 'terminal_input',
                        data: data
                    }));
                }
            });

            // 更新终端标题
            document.getElementById('terminalTitle').textContent = `远程终端 - ${agentId}`;
            
            // 显示欢迎信息
            terminal.write('\\r\\n\\x1b[32m🔗 RemoteSSL 远程终端已连接\\x1b[0m\\r\\n');
            terminal.write(`\\x1b[36mAgent ID: ${agentId}\\x1b[0m\\r\\n`);
            terminal.write('\\r\\n');
        }

        function disconnect() {
            if (websocket) {
                websocket.close();
                websocket = null;
            }
            
            if (terminal) {
                terminal.dispose();
                terminal = null;
                fitAddon = null;
            }
            
            isConnected = false;
            updateStatus(false);
            
            // 显示连接面板，隐藏终端
            document.getElementById('connectPanel').classList.remove('hidden');
            document.getElementById('terminalContainer').classList.remove('active');
            
            // 重置表单
            document.getElementById('agentId').value = '';
            document.getElementById('password').value = '';
            document.getElementById('connectBtn').disabled = false;
            
            showLoading(false);
        }

        function toggleFullscreen() {
            if (!document.fullscreenElement) {
                document.documentElement.requestFullscreen();
            } else {
                document.exitFullscreen();
            }
        }

        function handleResize() {
            if (terminal && fitAddon) {
                setTimeout(() => {
                    fitAddon.fit();
                    
                    // 发送终端大小变化
                    if (websocket && websocket.readyState === WebSocket.OPEN) {
                        websocket.send(JSON.stringify({
                            type: 'resize',
                            cols: terminal.cols,
                            rows: terminal.rows
                        }));
                    }
                }, 100);
            }
        }

        // 全屏变化监听
        document.addEventListener('fullscreenchange', handleResize);
        
        // 页面关闭时断开连接
        window.addEventListener('beforeunload', function() {
            if (websocket) {
                websocket.close();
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
        agents[agent_id] = {
            "websocket": websocket,
            "password": provided_password,
            "clients": {}
        }
        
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
                        client_ws = clients[client_id]["websocket"]
                        try:
                            await client_ws.send_json(data)
                        except:
                            # 客户端已断开，从agents中移除
                            if agent_id in agents and client_id in agents[agent_id]["clients"]:
                                del agents[agent_id]["clients"][client_id]
                        
                elif message_type == "heartbeat":
                    await websocket.send_json({"type": "heartbeat_ack"})
                    
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        logger.error(f"Agent {agent_id} error: {e}")
    finally:
        # 清理连接
        if agent_id in agents:
            # 通知所有客户端agent断开
            for client_id in list(agents[agent_id]["clients"].keys()):
                if client_id in clients:
                    try:
                        await clients[client_id]["websocket"].send_json({
                            "type": "error", 
                            "message": "Agent disconnected"
                        })
                    except:
                        pass
            del agents[agent_id]
        logger.info(f"Agent {agent_id} disconnected")

@app.websocket("/client/{agent_id}")
async def client_endpoint(websocket: WebSocket, agent_id: str):
    """Web 客户端连接端点"""
    await websocket.accept()
    client_id = secrets.token_hex(8)
    logger.info(f"Client {client_id} attempting to connect to agent {agent_id}")
    
    try:
        # 接收认证信息
        auth_data = await websocket.receive_json()
        provided_password = auth_data.get("password")
        
        if not provided_password:
            await websocket.send_json({"type": "error", "message": "Password required"})
            return
            
        # 检查 Agent 是否在线
        if agent_id not in agents:
            await websocket.send_json({"type": "error", "message": "Agent offline"})
            return
            
        # 验证密码
        if agents[agent_id]["password"] != provided_password:
            await websocket.send_json({"type": "error", "message": "Invalid password"})
            return
            
        # 存储客户端连接
        clients[client_id] = {
            "websocket": websocket,
            "agent_id": agent_id
        }
        
        # 在agent记录中添加客户端
        agents[agent_id]["clients"][client_id] = True
        
        logger.info(f"Client {client_id} connected to agent {agent_id}")
        
        # 发送连接成功消息
        await websocket.send_json({
            "type": "connected",
            "client_id": client_id,
            "agent_id": agent_id,
            "message": "Connected successfully"
        })
        
        # 通知 Agent 有新客户端连接
        agent_ws = agents[agent_id]["websocket"]
        await agent_ws.send_json({
            "type": "client_connected",
            "client_id": client_id
        })
        
        # 保持连接并处理消息
        while True:
            try:
                data = await websocket.receive_json()
                message_type = data.get("type")
                
                if message_type == "terminal_input":
                    # 转发输入给 Agent
                    data["client_id"] = client_id
                    await agent_ws.send_json(data)
                    
                elif message_type == "resize":
                    # 转发终端大小变化给 Agent
                    data["client_id"] = client_id
                    await agent_ws.send_json(data)
                    
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        logger.error(f"Client {client_id} error: {e}")
    finally:
        # 清理连接
        if client_id in clients:
            del clients[client_id]
            
        # 从agent中移除客户端
        if agent_id in agents and client_id in agents[agent_id]["clients"]:
            del agents[agent_id]["clients"][client_id]
            
            # 通知 Agent 客户端断开
            try:
                await agents[agent_id]["websocket"].send_json({
                    "type": "client_disconnected",
                    "client_id": client_id
                })
            except:
                pass
                
        logger.info(f"Client {client_id} disconnected")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000, log_level="info")