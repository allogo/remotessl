<?php
// 简单的数据库初始化脚本

ini_set('display_errors', 1);
error_reporting(E_ALL);

echo "<h1>Annic 数据库快速初始化</h1>\n";

try {
    // 连接MySQL
    $pdo = new PDO(
        "mysql:host=localhost;charset=utf8mb4",
        'root',
        '',
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
    );
    
    echo "<p style='color: green;'>✅ MySQL 连接成功</p>\n";
    
    // 创建数据库
    $pdo->exec("CREATE DATABASE IF NOT EXISTS annic_users CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
    echo "<p style='color: green;'>✅ 数据库 annic_users 创建成功</p>\n";
    
    // 选择数据库
    $pdo->exec("USE annic_users");
    
    // 创建用户表
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            username VARCHAR(100) UNIQUE NOT NULL,
            full_name VARCHAR(255) NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            member_level INT DEFAULT 0 COMMENT '0=免费版, 1=高级版, 2=企业版',
            email_verified BOOLEAN DEFAULT FALSE,
            email_verify_token VARCHAR(100) DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            last_login TIMESTAMP NULL
        )
    ");
    echo "<p style='color: green;'>✅ users 表创建成功</p>\n";
    
    // 创建使用统计表
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS usage_statistics (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            usage_date DATE NOT NULL,
            minutes_used INT DEFAULT 0,
            sessions_count INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE KEY unique_user_date (user_id, usage_date)
        )
    ");
    echo "<p style='color: green;'>✅ usage_statistics 表创建成功</p>\n";
    
    // 创建会话日志表
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS session_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            session_id VARCHAR(100) NOT NULL,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP NULL,
            duration_minutes INT DEFAULT 0,
            server_info VARCHAR(255) DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ");
    echo "<p style='color: green;'>✅ session_logs 表创建成功</p>\n";
    
    // 插入测试用户
    $stmt = $pdo->prepare("
        INSERT IGNORE INTO users (email, username, full_name, password_hash, member_level, email_verified) 
        VALUES (?, ?, ?, ?, ?, ?)
    ");
    
    // 测试用户1 - 密码是 'password'
    $stmt->execute([
        'test@annic.com', 
        'testuser', 
        '测试用户', 
        '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',
        1, 
        true
    ]);
    
    // 管理员用户 - 密码是 'password'  
    $stmt->execute([
        'admin@annic.com',
        'admin',
        '管理员',
        '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',
        2,
        true
    ]);
    
    echo "<p style='color: green;'>✅ 测试用户插入成功</p>\n";
    
    // 插入测试使用数据
    $pdo->exec("
        INSERT IGNORE INTO usage_statistics (user_id, usage_date, minutes_used, sessions_count) VALUES
        (1, CURDATE(), 45, 3),
        (1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 60, 2),
        (1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 30, 1)
    ");
    echo "<p style='color: green;'>✅ 测试数据插入成功</p>\n";
    
    // 验证表
    $stmt = $pdo->query("SHOW TABLES");
    $tables = $stmt->fetchAll(PDO::FETCH_COLUMN);
    
    echo "<h3>数据库表列表:</h3>\n";
    foreach ($tables as $table) {
        echo "<p style='color: green;'>✅ $table</p>\n";
    }
    
    // 检查用户数据
    $stmt = $pdo->query("SELECT COUNT(*) FROM users");
    $userCount = $stmt->fetchColumn();
    echo "<p><strong>用户总数:</strong> $userCount</p>\n";
    
    if ($userCount > 0) {
        $stmt = $pdo->query("SELECT username, email, member_level, email_verified FROM users");
        $users = $stmt->fetchAll();
        
        echo "<h3>测试账户:</h3>\n";
        foreach ($users as $user) {
            $levels = ['免费版', '高级版', '企业版'];
            $level = $levels[$user['member_level']] ?? '未知';
            $verified = $user['email_verified'] ? '✅' : '❌';
            echo "<p>👤 <strong>{$user['username']}</strong> ({$user['email']}) - {$level} {$verified}</p>\n";
        }
        
        echo "<div style='background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;'>\n";
        echo "<h4>🔑 测试登录信息:</h4>\n";
        echo "<p><strong>邮箱:</strong> test@annic.com 或 admin@annic.com</p>\n";
        echo "<p><strong>密码:</strong> password</p>\n";
        echo "</div>\n";
    }
    
    echo "<h2 style='color: green;'>🎉 数据库初始化完成！</h2>\n";
    echo "<div style='text-align: center; margin: 20px;'>\n";
    echo "<a href='test.php' style='margin: 10px; padding: 10px 20px; background: #2196F3; color: white; text-decoration: none; border-radius: 5px;'>测试系统</a>\n";
    echo "<a href='register_test.html' style='margin: 10px; padding: 10px 20px; background: #4CAF50; color: white; text-decoration: none; border-radius: 5px;'>测试注册</a>\n";
    echo "<a href='index.php' style='margin: 10px; padding: 10px 20px; background: #FF9800; color: white; text-decoration: none; border-radius: 5px;'>返回首页</a>\n";
    echo "</div>\n";
    
} catch (PDOException $e) {
    echo "<p style='color: red;'>❌ 错误: " . $e->getMessage() . "</p>\n";
    
    if (strpos($e->getMessage(), 'Access denied') !== false) {
        echo "<p><strong>解决方案:</strong> 检查MySQL用户名密码是否正确</p>\n";
    } elseif (strpos($e->getMessage(), "Can't connect") !== false) {
        echo "<p><strong>解决方案:</strong> 确保MySQL服务已启动</p>\n";
    }
}
?>