<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

require_once __DIR__ . '/../includes/User.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'message' => 'Method not allowed']);
    exit;
}

$input = json_decode(file_get_contents('php://input'), true);
$action = $input['action'] ?? '';

$user = new User();

switch ($action) {
    case 'register':
        $email = $input['email'] ?? '';
        $password = $input['password'] ?? '';
        $username = $input['username'] ?? '';
        $full_name = $input['full_name'] ?? '';

        if (empty($email) || empty($password) || empty($username) || empty($full_name)) {
            echo json_encode(['success' => false, 'message' => '所有字段都是必填的']);
            break;
        }

        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            echo json_encode(['success' => false, 'message' => '邮箱格式不正确']);
            break;
        }

        $result = $user->register($email, $password, $username, $full_name);
        echo json_encode($result);
        break;

    case 'login':
        $email = $input['email'] ?? '';
        $password = $input['password'] ?? '';

        if (empty($email) || empty($password)) {
            echo json_encode(['success' => false, 'message' => '邮箱和密码不能为空']);
            break;
        }

        $result = $user->login($email, $password);
        echo json_encode($result);
        break;

    case 'verify_email':
        $token = $input['token'] ?? '';

        if (empty($token)) {
            echo json_encode(['success' => false, 'message' => '验证令牌不能为空']);
            break;
        }

        $result = $user->verifyEmail($token);
        echo json_encode($result);
        break;

    case 'check_quota':
        session_start();
        if (!isset($_SESSION['user_id'])) {
            echo json_encode(['success' => false, 'message' => '未登录']);
            break;
        }

        $quota_info = $user->checkDailyQuota($_SESSION['user_id']);
        if ($quota_info) {
            echo json_encode(['success' => true, 'data' => $quota_info]);
        } else {
            echo json_encode(['success' => false, 'message' => '无法获取配额信息']);
        }
        break;

    case 'get_profile':
        session_start();
        if (!isset($_SESSION['user_id'])) {
            echo json_encode(['success' => false, 'message' => '未登录']);
            break;
        }

        $user_info = $user->getUserById($_SESSION['user_id']);
        if ($user_info) {
            echo json_encode(['success' => true, 'data' => $user_info]);
        } else {
            echo json_encode(['success' => false, 'message' => '用户不存在']);
        }
        break;

    case 'logout':
        session_start();
        session_destroy();
        echo json_encode(['success' => true, 'message' => '已退出登录']);
        break;

    default:
        echo json_encode(['success' => false, 'message' => '无效的操作']);
        break;
}
?>