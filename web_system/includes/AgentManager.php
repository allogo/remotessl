<?php

class AgentManager {
    private $pdo;
    
    public function __construct() {
        require_once __DIR__ . '/../config/database.php';
        $database = new Database();
        $this->pdo = $database->getConnection();
        
        // 创建 agents 表（如果不存在）
        $this->createAgentsTable();
    }
    
    private function createAgentsTable() {
        $sql = "CREATE TABLE IF NOT EXISTS user_agents (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            agent_id CHAR(8) UNIQUE NOT NULL COMMENT '8位数字ID',
            agent_password VARCHAR(255) NOT NULL,
            agent_name VARCHAR(100) DEFAULT NULL,
            device_info VARCHAR(255) DEFAULT NULL,
            status ENUM('active', 'inactive', 'online', 'offline') DEFAULT 'active',
            last_seen TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_user_agents (user_id),
            INDEX idx_agent_status (agent_id, status)
        )";
        
        $this->pdo->exec($sql);
    }
    
    /**
     * 为用户生成新的Agent凭据
     */
    public function generateAgentCredentials($user_id, $agent_name = null, $device_info = null) {
        try {
            // 生成8位数字Agent ID (符合cmd.nukienx.com要求)
            $agent_id = $this->generateUniqueAgentId();
            
            // 生成随机密码
            $agent_password = $this->generateSecurePassword();
            
            // 哈希密码存储
            $password_hash = password_hash($agent_password, PASSWORD_DEFAULT);
            
            $sql = "INSERT INTO user_agents (user_id, agent_id, agent_password, agent_name, device_info) 
                    VALUES (?, ?, ?, ?, ?)";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$user_id, $agent_id, $password_hash, $agent_name, $device_info]);
            
            return [
                'success' => true,
                'agent_id' => $agent_id,
                'agent_password' => $agent_password,
                'server_url' => 'cmd.nukienx.com',
                'connection_info' => [
                    'websocket_url' => 'wss://cmd.nukienx.com',
                    'agent_id' => $agent_id,
                    'password' => $agent_password,
                    'user_id' => $user_id
                ]
            ];
            
        } catch (PDOException $e) {
            return [
                'success' => false,
                'message' => '生成Agent凭据失败: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * 验证Agent凭据
     */
    public function validateAgentCredentials($agent_id, $password) {
        try {
            $sql = "SELECT ua.*, u.username, u.member_level, u.email 
                    FROM user_agents ua 
                    JOIN users u ON ua.user_id = u.id 
                    WHERE ua.agent_id = ? AND ua.status = 'active'";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$agent_id]);
            $agent = $stmt->fetch();
            
            if ($agent && password_verify($password, $agent['agent_password'])) {
                // 更新最后见面时间
                $this->updateAgentLastSeen($agent_id);
                
                return [
                    'success' => true,
                    'agent' => $agent,
                    'permissions' => $this->getUserPermissions($agent['member_level'])
                ];
            }
            
            return ['success' => false, 'message' => '无效的Agent凭据'];
            
        } catch (PDOException $e) {
            return ['success' => false, 'message' => 'Agent验证失败: ' . $e->getMessage()];
        }
    }
    
    /**
     * 获取用户的所有Agent
     */
    public function getUserAgents($user_id) {
        try {
            $sql = "SELECT agent_id, agent_name, device_info, status, last_seen, created_at 
                    FROM user_agents 
                    WHERE user_id = ? AND status != 'inactive'
                    ORDER BY created_at DESC";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$user_id]);
            
            return [
                'success' => true,
                'agents' => $stmt->fetchAll()
            ];
            
        } catch (PDOException $e) {
            return ['success' => false, 'message' => '获取Agent列表失败'];
        }
    }
    
    /**
     * 删除Agent
     */
    public function deleteAgent($user_id, $agent_id) {
        try {
            $sql = "UPDATE user_agents SET status = 'inactive' 
                    WHERE user_id = ? AND agent_id = ?";
            $stmt = $this->pdo->prepare($sql);
            $result = $stmt->execute([$user_id, $agent_id]);
            
            return [
                'success' => $result,
                'message' => $result ? 'Agent已删除' : 'Agent删除失败'
            ];
            
        } catch (PDOException $e) {
            return ['success' => false, 'message' => 'Agent删除失败'];
        }
    }
    
    /**
     * 更新Agent状态
     */
    public function updateAgentStatus($agent_id, $status) {
        try {
            $sql = "UPDATE user_agents SET status = ?, last_seen = CURRENT_TIMESTAMP 
                    WHERE agent_id = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$status, $agent_id]);
            
            return ['success' => true];
            
        } catch (PDOException $e) {
            return ['success' => false, 'message' => '更新Agent状态失败'];
        }
    }
    
    /**
     * 记录Agent会话
     */
    public function recordAgentSession($agent_id, $start_time = null, $duration = 0) {
        try {
            // 获取user_id
            $sql = "SELECT user_id FROM user_agents WHERE agent_id = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$agent_id]);
            $agent = $stmt->fetch();
            
            if (!$agent) return ['success' => false, 'message' => 'Agent不存在'];
            
            // 创建会话记录表（如果不存在）
            $this->createSessionTable();
            
            $sql = "INSERT INTO agent_sessions (user_id, agent_id, start_time, duration, end_time) 
                    VALUES (?, ?, ?, ?, ?)";
            $stmt = $this->pdo->prepare($sql);
            $start = $start_time ?: date('Y-m-d H:i:s');
            $end = $duration > 0 ? date('Y-m-d H:i:s', strtotime($start) + $duration) : null;
            
            $stmt->execute([$agent['user_id'], $agent_id, $start, $duration, $end]);
            
            return ['success' => true];
            
        } catch (PDOException $e) {
            return ['success' => false, 'message' => '记录会话失败'];
        }
    }
    
    private function createSessionTable() {
        $sql = "CREATE TABLE IF NOT EXISTS agent_sessions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            agent_id VARCHAR(50) NOT NULL,
            start_time TIMESTAMP NOT NULL,
            end_time TIMESTAMP NULL,
            duration INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_user_sessions (user_id, start_time)
        )";
        
        $this->pdo->exec($sql);
    }
    
    /**
     * 生成唯一的8位数字Agent ID
     */
    private function generateUniqueAgentId() {
        $max_attempts = 10;
        $attempt = 0;
        
        do {
            // 生成8位数字ID
            $agent_id = str_pad(mt_rand(10000000, 99999999), 8, '0', STR_PAD_LEFT);
            
            // 检查是否已存在
            $sql = "SELECT COUNT(*) FROM user_agents WHERE agent_id = ?";
            $stmt = $this->pdo->prepare($sql);
            $stmt->execute([$agent_id]);
            $exists = $stmt->fetchColumn() > 0;
            
            $attempt++;
            
            if (!$exists) {
                return $agent_id;
            }
            
        } while ($attempt < $max_attempts);
        
        // 如果多次尝试都重复，抛出异常
        throw new Exception('无法生成唯一的Agent ID，请重试');
    }

    private function generateSecurePassword($length = 16) {
        $chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
        return substr(str_shuffle(str_repeat($chars, ceil($length / strlen($chars)))), 0, $length);
    }
    
    private function updateAgentLastSeen($agent_id) {
        $sql = "UPDATE user_agents SET last_seen = CURRENT_TIMESTAMP WHERE agent_id = ?";
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([$agent_id]);
    }
    
    private function getUserPermissions($member_level) {
        switch ($member_level) {
            case 0: // 免费版
                return [
                    'daily_minutes' => 60,
                    'max_agents' => 2,
                    'features' => ['basic_terminal']
                ];
            case 1: // 高级版
                return [
                    'daily_minutes' => 480, // 8小时
                    'max_agents' => 10,
                    'features' => ['basic_terminal', 'file_transfer', 'custom_themes']
                ];
            case 2: // 企业版
                return [
                    'daily_minutes' => -1, // 无限制
                    'max_agents' => -1, // 无限制
                    'features' => ['basic_terminal', 'file_transfer', 'custom_themes', 'priority_support', 'team_management']
                ];
            default:
                return [
                    'daily_minutes' => 0,
                    'max_agents' => 0,
                    'features' => []
                ];
        }
    }
    
    /**
     * 生成连接二维码数据
     */
    public function generateConnectionQR($agent_id, $password) {
        $connection_data = [
            'server' => 'cmd.nukienx.com',
            'agent_id' => $agent_id,
            'password' => $password,
            'protocol' => 'wss',
            'app' => 'annic'
        ];
        
        // 生成annic://协议的连接URL
        $qr_url = 'annic://connect?' . http_build_query([
            'server' => $connection_data['server'],
            'agent' => $connection_data['agent_id'],
            'password' => $connection_data['password']
        ]);
        
        return [
            'url' => $qr_url,
            'data' => $connection_data
        ];
    }
}
?>