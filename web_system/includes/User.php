<?php
require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../config/config.php';

class User {
    private $db;
    private $pdo;

    public function __construct() {
        $this->db = new Database();
        $this->pdo = $this->db->getConnection();
    }

    // 用户注册
    public function register($email, $password, $username, $full_name) {
        try {
            // 检查邮箱是否已存在
            if ($this->emailExists($email)) {
                return ['success' => false, 'message' => '邮箱已被注册'];
            }

            // 检查用户名是否已存在
            if ($this->usernameExists($username)) {
                return ['success' => false, 'message' => '用户名已被使用'];
            }

            // 密码强度验证
            if (strlen($password) < PASSWORD_MIN_LENGTH) {
                return ['success' => false, 'message' => '密码长度至少' . PASSWORD_MIN_LENGTH . '位'];
            }

            // 生成密码哈希和验证token
            $password_hash = password_hash($password, PASSWORD_DEFAULT);
            $verification_token = bin2hex(random_bytes(32));

            $sql = "INSERT INTO users (email, password_hash, username, full_name, verification_token) 
                    VALUES (?, ?, ?, ?, ?)";
            $stmt = $this->pdo->prepare($sql);
            $result = $stmt->execute([$email, $password_hash, $username, $full_name, $verification_token]);

            if ($result) {
                $user_id = $this->pdo->lastInsertId();
                // 发送验证邮件（这里简化处理）
                $this->sendVerificationEmail($email, $verification_token);
                
                return [
                    'success' => true, 
                    'message' => '注册成功，请查收验证邮件',
                    'user_id' => $user_id
                ];
            }

            return ['success' => false, 'message' => '注册失败，请重试'];

        } catch (PDOException $e) {
            return ['success' => false, 'message' => '系统错误：' . $e->getMessage()];
        }
    }

    // 用户登录
    public function login($email, $password) {
        try {
            $sql = "SELECT * FROM users WHERE email = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$email]);
            $user = $stmt->fetch();

            if ($user && password_verify($password, $user['password_hash'])) {
                if (!$user['email_verified']) {
                    return ['success' => false, 'message' => '请先验证邮箱'];
                }

                // 更新最后登录时间
                $this->updateLastLogin($user['id']);

                // 生成会话或JWT token
                session_start();
                $_SESSION['user_id'] = $user['id'];
                $_SESSION['email'] = $user['email'];
                $_SESSION['username'] = $user['username'];
                $_SESSION['member_level'] = $user['member_level'];

                return [
                    'success' => true,
                    'message' => '登录成功',
                    'user' => [
                        'id' => $user['id'],
                        'email' => $user['email'],
                        'username' => $user['username'],
                        'full_name' => $user['full_name'],
                        'member_level' => $user['member_level']
                    ]
                ];
            }

            return ['success' => false, 'message' => '邮箱或密码错误'];

        } catch (PDOException $e) {
            return ['success' => false, 'message' => '系统错误：' . $e->getMessage()];
        }
    }

    // 邮箱验证
    public function verifyEmail($token) {
        try {
            $sql = "UPDATE users SET email_verified = TRUE, verification_token = NULL 
                    WHERE verification_token = ?";
            $stmt = $this->pdo->prepare($sql);
            $result = $stmt->execute([$token]);

            return $stmt->rowCount() > 0 ? 
                ['success' => true, 'message' => '邮箱验证成功'] :
                ['success' => false, 'message' => '验证链接无效'];

        } catch (PDOException $e) {
            return ['success' => false, 'message' => '系统错误：' . $e->getMessage()];
        }
    }

    // 获取用户信息
    public function getUserById($user_id) {
        try {
            $sql = "SELECT id, email, username, full_name, member_level, created_at, last_login 
                    FROM users WHERE id = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$user_id]);
            return $stmt->fetch();
        } catch (PDOException $e) {
            return false;
        }
    }

    // 更新会员等级
    public function updateMemberLevel($user_id, $level, $duration_months = 1) {
        try {
            $this->pdo->beginTransaction();

            // 更新用户会员等级
            $sql = "UPDATE users SET member_level = ? WHERE id = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$level, $user_id]);

            // 添加订阅记录
            $start_date = date('Y-m-d');
            $end_date = date('Y-m-d', strtotime("+{$duration_months} months"));
            
            $price = $this->getMemberPrice($level, $duration_months);
            
            $sql = "INSERT INTO subscriptions (user_id, member_level, start_date, end_date, price) 
                    VALUES (?, ?, ?, ?, ?)";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$user_id, $level, $start_date, $end_date, $price]);

            $this->pdo->commit();
            return ['success' => true, 'message' => '会员升级成功'];

        } catch (PDOException $e) {
            $this->pdo->rollBack();
            return ['success' => false, 'message' => '升级失败：' . $e->getMessage()];
        }
    }

    // 记录使用时长
    public function logUsage($user_id, $session_id, $duration_minutes, $server_info = []) {
        try {
            $sql = "INSERT INTO usage_logs (user_id, session_id, duration_minutes, ip_address, user_agent, server_info) 
                    VALUES (?, ?, ?, ?, ?, ?)";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([
                $user_id,
                $session_id,
                $duration_minutes,
                $_SERVER['REMOTE_ADDR'] ?? '',
                $_SERVER['HTTP_USER_AGENT'] ?? '',
                json_encode($server_info)
            ]);
            return true;
        } catch (PDOException $e) {
            return false;
        }
    }

    // 检查今日使用配额
    public function checkDailyQuota($user_id) {
        try {
            $user = $this->getUserById($user_id);
            if (!$user) return false;

            // 获取今日使用时长
            $sql = "SELECT SUM(duration_minutes) as daily_usage 
                    FROM usage_logs 
                    WHERE user_id = ? AND DATE(start_time) = CURDATE()";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$user_id]);
            $result = $stmt->fetch();
            $daily_usage = $result['daily_usage'] ?? 0;

            // 获取配额限制
            $quota = $this->getMemberQuota($user['member_level']);
            
            return [
                'daily_usage' => $daily_usage,
                'quota_limit' => $quota,
                'remaining' => $quota == -1 ? -1 : max(0, $quota - $daily_usage),
                'can_use' => $quota == -1 || $daily_usage < $quota
            ];

        } catch (PDOException $e) {
            return false;
        }
    }

    // 私有辅助方法
    private function emailExists($email) {
        $sql = "SELECT id FROM users WHERE email = ?";
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([$email]);
        return $stmt->rowCount() > 0;
    }

    private function usernameExists($username) {
        $sql = "SELECT id FROM users WHERE username = ?";
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([$username]);
        return $stmt->rowCount() > 0;
    }

    private function updateLastLogin($user_id) {
        $sql = "UPDATE users SET last_login = NOW() WHERE id = ?";
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([$user_id]);
    }

    private function sendVerificationEmail($email, $token) {
        // 这里实现邮件发送逻辑
        // 简化处理，实际应用中使用PHPMailer或类似库
        $verification_url = BASE_URL . "/verify.php?token=" . $token;
        // mail($email, "Annic 邮箱验证", "请点击链接验证邮箱: " . $verification_url);
    }

    private function getMemberPrice($level, $months) {
        switch ($level) {
            case MEMBER_PREMIUM:
                return $months == 12 ? PREMIUM_PRICE_YEAR : PREMIUM_PRICE_MONTH * $months;
            case MEMBER_ENTERPRISE:
                return $months == 12 ? ENTERPRISE_PRICE_YEAR : ENTERPRISE_PRICE_MONTH * $months;
            default:
                return 0;
        }
    }

    private function getMemberQuota($level) {
        switch ($level) {
            case MEMBER_PREMIUM:
                return PREMIUM_QUOTA;
            case MEMBER_ENTERPRISE:
                return ENTERPRISE_QUOTA;
            default:
                return FREE_QUOTA;
        }
    }
}
?>