<?php
session_start();

// 检查用户是否已登录
if (!isset($_SESSION['user_id'])) {
    header('Location: index.php');
    exit;
}

require_once __DIR__ . '/includes/User.php';
$user = new User();
$user_info = $user->getUserById($_SESSION['user_id']);

if (!$user_info) {
    session_destroy();
    header('Location: index.php');
    exit;
}

// 获取会员等级名称
function getMemberLevelName($level) {
    switch ($level) {
        case 1: return '高级版';
        case 2: return '企业版';
        default: return '免费版';
    }
}

// 获取会员等级样式
function getMemberLevelClass($level) {
    switch ($level) {
        case 1: return 'member-premium';
        case 2: return 'member-enterprise';
        default: return 'member-free';
    }
}
?>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>仪表板 - Annic</title>
    <link rel="stylesheet" href="assets/css/main.css">
    <style>
        .member-badge {
            display: inline-block;
            padding: 0.3rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            font-weight: 600;
            margin-left: 1rem;
        }
        .member-free {
            background: #e9ecef;
            color: #6c757d;
        }
        .member-premium {
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            color: white;
        }
        .member-enterprise {
            background: linear-gradient(135deg, #ffd700, #ff8c00);
            color: white;
        }
        .action-button {
            margin: 0.5rem;
            padding: 0.8rem 1.5rem;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
        }
        .btn-connect {
            background: linear-gradient(135deg, var(--success-color), #20c997);
            color: white;
        }
        .btn-connect:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(6, 214, 160, 0.3);
        }
        .btn-upgrade {
            background: linear-gradient(135deg, var(--warning-color), #ff9500);
            color: white;
        }
        .btn-upgrade:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(255, 209, 102, 0.3);
        }
        .connection-status {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 0.5rem;
        }
        .status-offline {
            background: #dc3545;
        }
        .status-online {
            background: #28a745;
            box-shadow: 0 0 10px rgba(40, 167, 69, 0.5);
        }
        .quick-actions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 2rem;
        }
        .quick-action {
            background: white;
            border: 2px solid #eee;
            border-radius: 15px;
            padding: 1.5rem;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            color: var(--dark-color);
        }
        .quick-action:hover {
            border-color: var(--primary-color);
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }
        .quick-action-icon {
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }
        .usage-chart {
            height: 200px;
            background: #f8f9fa;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-top: 1rem;
            color: #666;
        }
    </style>
</head>
<body>
    <!-- 导航栏 -->
    <nav class="navbar">
        <div class="nav-container">
            <div class="logo">Annic</div>
            
            <ul class="nav-menu">
                <li><a href="dashboard.php" class="nav-link">仪表板</a></li>
                <li><a href="#" class="nav-link">连接管理</a></li>
                <li><a href="#" class="nav-link">设置</a></li>
                <li><a href="index.php" class="nav-link">主页</a></li>
            </ul>
            
            <div class="auth-buttons">
                <span style="color: var(--dark-color); font-weight: 500;">
                    欢迎，<?php echo htmlspecialchars($user_info['username']); ?>
                </span>
                <button id="logoutBtn" class="btn btn-primary">退出</button>
            </div>
        </div>
    </nav>

    <!-- 仪表板内容 -->
    <div class="dashboard">
        <!-- 用户信息头部 -->
        <div class="dashboard-header">
            <div class="container">
                <div class="user-info">
                    <div class="user-avatar">
                        <?php echo strtoupper(substr($user_info['username'], 0, 1)); ?>
                    </div>
                    <div>
                        <h2><?php echo htmlspecialchars($user_info['full_name']); ?></h2>
                        <p style="color: #666;">
                            <?php echo htmlspecialchars($user_info['email']); ?>
                            <span class="member-badge <?php echo getMemberLevelClass($user_info['member_level']); ?>">
                                <?php echo getMemberLevelName($user_info['member_level']); ?>
                            </span>
                        </p>
                    </div>
                </div>
                
                <div style="margin-top: 1rem;">
                    <span class="connection-status status-offline"></span>
                    <span>当前状态：未连接</span>
                </div>
            </div>
        </div>

        <div class="container">
            <!-- 快速操作 -->
            <div class="quick-actions">
                <a href="#" class="quick-action" onclick="createNewAgent()">
                    <div class="quick-action-icon">🔑</div>
                    <h4>创建Agent</h4>
                    <p>生成远程连接凭据</p>
                </a>
                
                <a href="#" class="quick-action" onclick="showMyAgents()">
                    <div class="quick-action-icon">📱</div>
                    <h4>我的设备</h4>
                    <p>管理所有连接设备</p>
                </a>
                
                <a href="#" class="quick-action" onclick="downloadClient()">
                    <div class="quick-action-icon">💻</div>
                    <h4>下载客户端</h4>
                    <p>获取桌面/移动客户端</p>
                </a>
                
                <a href="#" class="quick-action" onclick="showConnectionGuide()">
                    <div class="quick-action-icon">📖</div>
                    <h4>连接教程</h4>
                    <p>如何连接到远程终端</p>
                </a>
            </div>
            
            <!-- Agent管理区域 -->
            <div class="dashboard-card">
                <h3>🔐 设备管理</h3>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                    <p>管理您的远程连接设备和凭据</p>
                    <button onclick="createNewAgent()" class="btn btn-primary">创建新Agent</button>
                </div>
                <div id="agentsList">
                    <div style="text-align: center; padding: 2rem; color: #666;">
                        正在加载设备列表...
                    </div>
                </div>
            </div>

            <!-- 主要信息面板 -->
            <div class="dashboard-grid">
                <!-- 使用配额 -->
                <div class="dashboard-card">
                    <h3>今日使用配额</h3>
                    <div class="quota-bar">
                        <div class="quota-fill" style="width: 0%"></div>
                    </div>
                    <p id="quotaText">加载中...</p>
                    
                    <?php if ($user_info['member_level'] == 0): ?>
                    <div style="margin-top: 1rem;">
                        <p style="color: #666; font-size: 0.9rem;">免费用户每日限制 60 分钟</p>
                        <a href="#" onclick="upgradeMembership()" class="action-button btn-upgrade">
                            升级会员
                        </a>
                    </div>
                    <?php endif; ?>
                </div>

                <!-- 使用统计 -->
                <div class="dashboard-card">
                    <h3>使用统计</h3>
                    <div class="stats-item">
                        <span>今日使用：</span>
                        <span id="todayMinutes">-- 分钟</span>
                    </div>
                    <div class="stats-item">
                        <span>本月使用：</span>
                        <span id="monthMinutes">-- 分钟</span>
                    </div>
                    <div class="stats-item">
                        <span>累计使用：</span>
                        <span id="totalMinutes">-- 分钟</span>
                    </div>
                    <div class="stats-item">
                        <span>注册时间：</span>
                        <span><?php echo date('Y-m-d', strtotime($user_info['created_at'])); ?></span>
                    </div>
                </div>

                <!-- 连接历史 -->
                <div class="dashboard-card">
                    <h3>最近连接</h3>
                    <div id="recentConnections">
                        <p style="color: #666; text-align: center; padding: 2rem;">暂无连接记录</p>
                    </div>
                </div>

                <!-- 使用趋势图 -->
                <div class="dashboard-card">
                    <h3>使用趋势</h3>
                    <div class="usage-chart">
                        <p>图表功能开发中...</p>
                    </div>
                </div>
            </div>

            <!-- 帮助和支持 -->
            <div class="dashboard-card" style="margin-top: 2rem;">
                <h3>帮助和支持</h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-top: 1rem;">
                    <a href="#" class="btn btn-outline" style="text-align: center; padding: 1rem;">
                        📖 使用文档
                    </a>
                    <a href="#" class="btn btn-outline" style="text-align: center; padding: 1rem;">
                        💬 在线客服
                    </a>
                    <a href="#" class="btn btn-outline" style="text-align: center; padding: 1rem;">
                        🐛 反馈问题
                    </a>
                    <a href="#" class="btn btn-outline" style="text-align: center; padding: 1rem;">
                        📧 联系我们
                    </a>
                </div>
            </div>
        </div>
    </div>

    <script src="assets/js/main.js"></script>
    <script>
        // 页面加载时获取Agent列表
        document.addEventListener('DOMContentLoaded', function() {
            loadAgentsList();
        });

        // 加载Agent列表
        async function loadAgentsList() {
            try {
                const response = await fetch('api/agent.php?action=get_agents');
                const data = await response.json();
                
                if (data.success) {
                    displayAgentsList(data.agents);
                } else {
                    document.getElementById('agentsList').innerHTML = '<p style="color: #666; text-align: center;">暂无设备</p>';
                }
            } catch (error) {
                document.getElementById('agentsList').innerHTML = '<p style="color: red; text-align: center;">加载失败</p>';
            }
        }

        // 显示Agent列表
        function displayAgentsList(agents) {
            const container = document.getElementById('agentsList');
            
            if (!agents || agents.length === 0) {
                container.innerHTML = `
                    <div style="text-align: center; padding: 2rem; color: #666;">
                        <p>🔌 还没有创建任何设备连接</p>
                        <button onclick="createNewAgent()" class="btn btn-primary" style="margin-top: 1rem;">创建第一个Agent</button>
                    </div>
                `;
                return;
            }
            
            let html = '';
            agents.forEach(agent => {
                const statusColor = agent.status === 'online' ? '#28a745' : '#6c757d';
                const statusText = agent.status === 'online' ? '在线' : '离线';
                const lastSeen = agent.last_seen ? new Date(agent.last_seen).toLocaleString('zh-CN') : '从未连接';
                
                html += `
                    <div class="agent-item" style="border: 1px solid #eee; border-radius: 10px; padding: 1rem; margin-bottom: 1rem; display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <div style="display: flex; align-items: center; gap: 0.5rem;">
                                <span style="display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: ${statusColor};"></span>
                                <strong>${agent.agent_name || agent.agent_id}</strong>
                                <span style="font-size: 0.9em; color: #666;">${statusText}</span>
                            </div>
                            <div style="font-size: 0.9em; color: #666; margin-top: 0.5rem;">
                                <div>ID: ${agent.agent_id}</div>
                                <div>设备: ${agent.device_info || '未知'}</div>
                                <div>最后在线: ${lastSeen}</div>
                                <div>创建时间: ${new Date(agent.created_at).toLocaleDateString('zh-CN')}</div>
                            </div>
                        </div>
                        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                            <button onclick="showAgentDetails('${agent.agent_id}')" class="btn btn-outline" style="font-size: 0.8em; padding: 0.3rem 0.8rem;">查看详情</button>
                            <button onclick="generateQRCode('${agent.agent_id}')" class="btn btn-outline" style="font-size: 0.8em; padding: 0.3rem 0.8rem;">生成二维码</button>
                            <button onclick="deleteAgent('${agent.agent_id}')" class="btn btn-outline" style="font-size: 0.8em; padding: 0.3rem 0.8rem; color: #dc3545; border-color: #dc3545;">删除</button>
                        </div>
                    </div>
                `;
            });
            
            container.innerHTML = html;
        }

        // 创建新Agent
        async function createNewAgent() {
            const modal = annicApp.createModal('创建新的远程连接', `
                <form onsubmit="handleCreateAgent(event)">
                    <div class="form-group">
                        <label>设备名称:</label>
                        <input type="text" id="agentName" placeholder="例如: MacBook Pro, iPhone 等" required>
                    </div>
                    <div class="form-group">
                        <label>设备信息:</label>
                        <input type="text" id="deviceInfo" placeholder="例如: macOS 14.0, iOS 17.0 等">
                    </div>
                    <button type="submit" class="btn btn-primary btn-full">创建Agent</button>
                </form>
                <div id="createAgentResult"></div>
            `);
        }

        // 处理创建Agent
        async function handleCreateAgent(event) {
            event.preventDefault();
            
            const agentName = document.getElementById('agentName').value;
            const deviceInfo = document.getElementById('deviceInfo').value;
            const resultDiv = document.getElementById('createAgentResult');
            
            resultDiv.innerHTML = '<div class="message info">正在创建Agent...</div>';
            
            try {
                const response = await fetch('api/agent.php', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        action: 'create_agent',
                        agent_name: agentName,
                        device_info: deviceInfo
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    resultDiv.innerHTML = `
                        <div class="message success">🎉 Agent创建成功！</div>
                        <div style="background: #f8f9fa; padding: 1rem; border-radius: 5px; margin: 1rem 0;">
                            <h4>🔐 连接凭据</h4>
                            <div style="font-family: monospace; background: white; padding: 0.5rem; border-radius: 3px; margin: 0.5rem 0;">
                                <strong>服务器:</strong> ${data.server_url}<br>
                                <strong>Agent ID:</strong> ${data.agent_id}<br>
                                <strong>密码:</strong> ${data.agent_password}
                            </div>
                            <div style="color: #856404; background: #fff3cd; padding: 0.5rem; border-radius: 3px; font-size: 0.9em;">
                                ⚠️ 请保存好这些信息，密码只显示一次！
                            </div>
                            <div style="margin-top: 1rem;">
                                <button onclick="copyCredentials('${data.agent_id}', '${data.agent_password}')" class="btn btn-outline">复制凭据</button>
                                <button onclick="generateQRForNew('${data.agent_id}', '${data.agent_password}')" class="btn btn-primary">生成二维码</button>
                            </div>
                        </div>
                    `;
                    
                    // 重新加载Agent列表
                    setTimeout(() => {
                        loadAgentsList();
                    }, 1000);
                } else {
                    resultDiv.innerHTML = `<div class="message error">创建失败: ${data.message}</div>`;
                }
                
            } catch (error) {
                resultDiv.innerHTML = `<div class="message error">创建失败: ${error.message}</div>`;
            }
        }

        // 下载客户端
        function downloadClient() {
            const modal = annicApp.createModal('下载客户端', `
                <div style="text-align: center;">
                    <h4 style="margin-bottom: 1rem;">选择您的平台</h4>
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem;">
                        <a href="#" class="btn btn-primary" style="padding: 1rem;">
                            🍎 macOS
                        </a>
                        <a href="#" class="btn btn-primary" style="padding: 1rem;">
                            📱 iOS
                        </a>
                        <a href="#" class="btn btn-primary" style="padding: 1rem;">
                            🤖 Android
                        </a>
                        <a href="#" class="btn btn-primary" style="padding: 1rem;">
                            🪟 Windows
                        </a>
                    </div>
                    <p style="margin-top: 1rem; color: #666; font-size: 0.9rem;">
                        或使用 Web 版本，无需下载安装
                    </p>
                </div>
            `);
        }

        // 显示设置
        function showSettings() {
            const modal = annicApp.createModal('设置', `
                <div>
                    <h4 style="margin-bottom: 1rem;">账户设置</h4>
                    <div style="margin-bottom: 1rem;">
                        <label>用户名：</label>
                        <input type="text" value="<?php echo htmlspecialchars($user_info['username']); ?>" readonly style="width: 100%; padding: 0.5rem; margin-top: 0.5rem; background: #f8f9fa;">
                    </div>
                    <div style="margin-bottom: 1rem;">
                        <label>邮箱：</label>
                        <input type="email" value="<?php echo htmlspecialchars($user_info['email']); ?>" readonly style="width: 100%; padding: 0.5rem; margin-top: 0.5rem; background: #f8f9fa;">
                    </div>
                    <div style="margin-top: 2rem;">
                        <button class="btn btn-outline btn-full" onclick="changePassword()">修改密码</button>
                    </div>
                </div>
            `);
        }

        // 升级会员
        function upgradeMembership() {
            window.location.href = 'index.php#pricing';
        }

        // 修改密码
        function changePassword() {
            annicApp.showMessage('密码修改功能开发中...', 'info');
        }

        // 复制凭据
        function copyCredentials(agentId, password) {
            const text = `服务器: cmd.nukienx.com\nAgent ID: ${agentId}\n密码: ${password}`;
            navigator.clipboard.writeText(text).then(() => {
                annicApp.showMessage('凭据已复制到剪贴板', 'success');
            });
        }

        // 为新创建的Agent生成二维码
        function generateQRForNew(agentId, password) {
            const qrUrl = `annic://connect?server=cmd.nukienx.com&agent=${agentId}&password=${password}`;
            showQRCodeModal(qrUrl, agentId);
        }

        // 为现有Agent生成二维码
        function generateQRCode(agentId) {
            annicApp.showMessage('请联系管理员重新生成密码以获取二维码', 'info');
        }

        // 显示二维码模态框
        function showQRCodeModal(qrUrl, agentId) {
            const modal = annicApp.createModal('连接二维码', `
                <div style="text-align: center;">
                    <div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <div id="qrcode-${agentId}" style="display: flex; justify-content: center;"></div>
                    </div>
                    <div style="background: #f8f9fa; padding: 1rem; border-radius: 5px; margin: 1rem 0;">
                        <p><strong>连接URL:</strong></p>
                        <div style="font-family: monospace; word-break: break-all; font-size: 0.8em; background: white; padding: 0.5rem; border-radius: 3px;">
                            ${qrUrl}
                        </div>
                    </div>
                    <div style="color: #666; font-size: 0.9em;">
                        <p>🔍 使用iOS客户端扫描此二维码即可快速连接</p>
                        <p>📱 或手动输入上述连接信息</p>
                    </div>
                </div>
            `);

            // 这里可以集成QR码生成库
            // 简单的文本显示作为替代
            setTimeout(() => {
                const qrContainer = document.getElementById(`qrcode-${agentId}`);
                if (qrContainer) {
                    qrContainer.innerHTML = `
                        <div style="border: 2px dashed #ccc; width: 200px; height: 200px; display: flex; align-items: center; justify-content: center; background: #f9f9f9;">
                            <div style="text-align: center; color: #666;">
                                <div>📱</div>
                                <div style="font-size: 0.8em; margin-top: 5px;">二维码位置</div>
                                <div style="font-size: 0.7em; margin-top: 5px;">需要QR码库支持</div>
                            </div>
                        </div>
                    `;
                }
            }, 100);
        }

        // 显示Agent详情
        function showAgentDetails(agentId) {
            const modal = annicApp.createModal('设备详情', `
                <div style="text-align: center; padding: 2rem;">
                    <p>Agent ID: <strong>${agentId}</strong></p>
                    <p>服务器: <strong>cmd.nukienx.com</strong></p>
                    <hr style="margin: 1rem 0;">
                    <h4>📋 连接说明</h4>
                    <div style="text-align: left; background: #f8f9fa; padding: 1rem; border-radius: 5px; margin: 1rem 0;">
                        <p><strong>桌面客户端:</strong></p>
                        <ol>
                            <li>下载并安装Annic桌面客户端</li>
                            <li>打开客户端，选择"连接到服务器"</li>
                            <li>输入服务器地址: cmd.nukienx.com</li>
                            <li>输入Agent ID和密码</li>
                            <li>点击连接开始远程会话</li>
                        </ol>
                        
                        <p style="margin-top: 1rem;"><strong>iOS客户端:</strong></p>
                        <ol>
                            <li>下载Annic iOS应用</li>
                            <li>扫描二维码或手动输入连接信息</li>
                            <li>开始远程终端会话</li>
                        </ol>
                    </div>
                    <button onclick="downloadClient()" class="btn btn-primary">下载客户端</button>
                </div>
            `);
        }

        // 删除Agent
        async function deleteAgent(agentId) {
            if (!confirm('确定要删除这个Agent吗？删除后将无法恢复。')) {
                return;
            }

            try {
                const response = await fetch('api/agent.php', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        action: 'delete_agent',
                        agent_id: agentId
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    annicApp.showMessage('Agent已删除', 'success');
                    loadAgentsList(); // 重新加载列表
                } else {
                    annicApp.showMessage(`删除失败: ${data.message}`, 'error');
                }
                
            } catch (error) {
                annicApp.showMessage(`删除失败: ${error.message}`, 'error');
            }
        }

        // 显示我的设备
        function showMyAgents() {
            loadAgentsList();
            document.getElementById('agentsList').scrollIntoView({ behavior: 'smooth' });
        }

        // 显示连接教程
        function showConnectionGuide() {
            const modal = annicApp.createModal('连接教程', `
                <div>
                    <h4>🚀 如何开始使用Annic远程终端</h4>
                    
                    <div style="margin: 1rem 0;">
                        <h5>第一步: 创建Agent</h5>
                        <p>在仪表板中点击"创建Agent"按钮，为您的设备生成唯一的连接凭据。</p>
                    </div>
                    
                    <div style="margin: 1rem 0;">
                        <h5>第二步: 下载客户端</h5>
                        <p>根据您的设备类型下载对应的Annic客户端：</p>
                        <ul>
                            <li><strong>macOS:</strong> 下载.dmg安装包</li>
                            <li><strong>iOS:</strong> 通过App Store或TestFlight安装</li>
                            <li><strong>Windows:</strong> 下载.exe安装程序</li>
                            <li><strong>Android:</strong> 下载APK文件</li>
                        </ul>
                    </div>
                    
                    <div style="margin: 1rem 0;">
                        <h5>第三步: 建立连接</h5>
                        <p>打开客户端，输入连接信息：</p>
                        <div style="background: #f8f9fa; padding: 0.5rem; border-radius: 3px; font-family: monospace;">
                            服务器: cmd.nukienx.com<br>
                            Agent ID: 您的Agent ID<br>
                            密码: 您的Agent密码
                        </div>
                    </div>
                    
                    <div style="margin: 1rem 0;">
                        <h5>第四步: 开始使用</h5>
                        <p>连接成功后，您就可以在客户端中使用远程终端功能了！</p>
                    </div>
                    
                    <div style="background: #e7f3ff; padding: 1rem; border-radius: 5px; margin: 1rem 0;">
                        <strong>💡 小贴士:</strong>
                        <ul style="margin: 0.5rem 0; padding-left: 1rem;">
                            <li>iOS客户端支持二维码快速连接</li>
                            <li>保持客户端在后台运行以接收连接</li>
                            <li>定期检查客户端更新获得最佳体验</li>
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin-top: 2rem;">
                        <button onclick="createNewAgent()" class="btn btn-primary">立即创建Agent</button>
                        <button onclick="downloadClient()" class="btn btn-outline">下载客户端</button>
                    </div>
                </div>
            `);
        }
    </script>
</body>
</html>