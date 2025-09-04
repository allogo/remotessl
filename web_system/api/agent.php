<?php
session_start();
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

require_once __DIR__ . '/../includes/AgentManager.php';

// 检查用户登录
if (!isset($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode(['success' => false, 'message' => '未登录']);
    exit;
}

$user_id = $_SESSION['user_id'];
$agentManager = new AgentManager();

$input = json_decode(file_get_contents('php://input'), true);
$action = $input['action'] ?? $_GET['action'] ?? '';

switch ($action) {
    case 'create_agent':
        $agent_name = $input['agent_name'] ?? null;
        $device_info = $input['device_info'] ?? null;
        
        $result = $agentManager->generateAgentCredentials($user_id, $agent_name, $device_info);
        echo json_encode($result);
        break;
        
    case 'get_agents':
        $result = $agentManager->getUserAgents($user_id);
        echo json_encode($result);
        break;
        
    case 'delete_agent':
        $agent_id = $input['agent_id'] ?? '';
        if (empty($agent_id)) {
            echo json_encode(['success' => false, 'message' => 'Agent ID不能为空']);
            break;
        }
        
        $result = $agentManager->deleteAgent($user_id, $agent_id);
        echo json_encode($result);
        break;
        
    case 'generate_qr':
        $agent_id = $input['agent_id'] ?? '';
        $password = $input['password'] ?? '';
        
        if (empty($agent_id) || empty($password)) {
            echo json_encode(['success' => false, 'message' => '参数不完整']);
            break;
        }
        
        $qr_data = $agentManager->generateConnectionQR($agent_id, $password);
        echo json_encode(['success' => true, 'qr_data' => $qr_data]);
        break;
        
    case 'validate_agent':
        // 用于外部服务验证Agent凭据
        $agent_id = $input['agent_id'] ?? '';
        $password = $input['password'] ?? '';
        
        if (empty($agent_id) || empty($password)) {
            echo json_encode(['success' => false, 'message' => '凭据不完整']);
            break;
        }
        
        $result = $agentManager->validateAgentCredentials($agent_id, $password);
        echo json_encode($result);
        break;
        
    case 'update_status':
        $agent_id = $input['agent_id'] ?? '';
        $status = $input['status'] ?? '';
        
        if (empty($agent_id) || empty($status)) {
            echo json_encode(['success' => false, 'message' => '参数不完整']);
            break;
        }
        
        $result = $agentManager->updateAgentStatus($agent_id, $status);
        echo json_encode($result);
        break;
        
    case 'get_connection_info':
        // 获取连接信息供客户端使用
        echo json_encode([
            'success' => true,
            'connection_info' => [
                'server_url' => 'cmd.nukienx.com',
                'websocket_url' => 'wss://cmd.nukienx.com',
                'protocol' => 'websocket',
                'supported_features' => ['terminal', 'file_transfer', 'heartbeat'],
                'connection_guide' => [
                    'step1' => '创建Agent凭据',
                    'step2' => '下载客户端或使用二维码连接',
                    'step3' => '输入Agent ID和密码',
                    'step4' => '开始远程终端会话'
                ]
            ]
        ]);
        break;
        
    default:
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => '无效的操作']);
        break;
}
?>