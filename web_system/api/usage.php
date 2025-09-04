<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

require_once __DIR__ . '/../includes/User.php';

session_start();
if (!isset($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode(['success' => false, 'message' => '未登录']);
    exit;
}

$user = new User();
$user_id = $_SESSION['user_id'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    $action = $input['action'] ?? '';

    switch ($action) {
        case 'start_session':
            // 检查配额
            $quota_info = $user->checkDailyQuota($user_id);
            if (!$quota_info || !$quota_info['can_use']) {
                echo json_encode([
                    'success' => false, 
                    'message' => '今日配额已用完',
                    'quota_info' => $quota_info
                ]);
                break;
            }

            // 生成会话ID
            $session_id = uniqid('annic_', true);
            $_SESSION['remote_session_id'] = $session_id;
            $_SESSION['session_start_time'] = time();

            echo json_encode([
                'success' => true,
                'session_id' => $session_id,
                'quota_info' => $quota_info
            ]);
            break;

        case 'end_session':
            if (!isset($_SESSION['remote_session_id']) || !isset($_SESSION['session_start_time'])) {
                echo json_encode(['success' => false, 'message' => '没有活动会话']);
                break;
            }

            $session_id = $_SESSION['remote_session_id'];
            $duration_minutes = (time() - $_SESSION['session_start_time']) / 60;
            
            $server_info = [
                'server_type' => $input['server_type'] ?? 'unknown',
                'client_type' => $input['client_type'] ?? 'web',
                'commands_count' => $input['commands_count'] ?? 0
            ];

            $result = $user->logUsage($user_id, $session_id, ceil($duration_minutes), $server_info);

            unset($_SESSION['remote_session_id']);
            unset($_SESSION['session_start_time']);

            echo json_encode([
                'success' => true,
                'duration_minutes' => ceil($duration_minutes),
                'logged' => $result
            ]);
            break;

        default:
            echo json_encode(['success' => false, 'message' => '无效操作']);
            break;
    }
} else if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    $action = $_GET['action'] ?? '';

    switch ($action) {
        case 'stats':
            // 获取使用统计
            $db = new Database();
            $pdo = $db->getConnection();

            // 今日使用
            $sql = "SELECT COUNT(*) as sessions, SUM(duration_minutes) as total_minutes 
                    FROM usage_logs 
                    WHERE user_id = ? AND DATE(start_time) = CURDATE()";
            $stmt = $pdo->prepare($sql);
            $stmt->execute([$user_id]);
            $today = $stmt->fetch();

            // 本月使用
            $sql = "SELECT COUNT(*) as sessions, SUM(duration_minutes) as total_minutes 
                    FROM usage_logs 
                    WHERE user_id = ? AND YEAR(start_time) = YEAR(CURDATE()) AND MONTH(start_time) = MONTH(CURDATE())";
            $stmt = $pdo->prepare($sql);
            $stmt->execute([$user_id]);
            $this_month = $stmt->fetch();

            // 总使用
            $sql = "SELECT COUNT(*) as sessions, SUM(duration_minutes) as total_minutes 
                    FROM usage_logs 
                    WHERE user_id = ?";
            $stmt = $pdo->prepare($sql);
            $stmt->execute([$user_id]);
            $total = $stmt->fetch();

            // 最近7天使用情况
            $sql = "SELECT DATE(start_time) as date, COUNT(*) as sessions, SUM(duration_minutes) as minutes
                    FROM usage_logs 
                    WHERE user_id = ? AND start_time >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
                    GROUP BY DATE(start_time)
                    ORDER BY date DESC";
            $stmt = $pdo->prepare($sql);
            $stmt->execute([$user_id]);
            $weekly = $stmt->fetchAll();

            echo json_encode([
                'success' => true,
                'data' => [
                    'today' => $today,
                    'this_month' => $this_month,
                    'total' => $total,
                    'weekly_chart' => $weekly,
                    'quota_info' => $user->checkDailyQuota($user_id)
                ]
            ]);
            break;

        default:
            echo json_encode(['success' => false, 'message' => '无效操作']);
            break;
    }
}
?>