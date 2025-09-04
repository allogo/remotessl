<?php
// 数据库初始化脚本

ini_set('display_errors', 1);
error_reporting(E_ALL);

echo "<h1>Annic 数据库初始化</h1>\n";

try {
    // 连接MySQL（不指定数据库）
    $pdo = new PDO(
        "mysql:host=localhost;charset=utf8mb4",
        'root',
        '',
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::MYSQL_ATTR_USE_BUFFERED_QUERY => true
        ]
    );
    
    echo "<p style='color: green;'>✅ MySQL 连接成功</p>\n";
    
    // 读取并执行SQL文件
    $sql = file_get_contents(__DIR__ . '/setup_database.sql');
    
    // 分割SQL语句（以分号为分隔符）
    $statements = array_filter(
        array_map('trim', explode(';', $sql)),
        function($statement) {
            return !empty($statement) && !preg_match('/^\s*--/', $statement);
        }
    );
    
    echo "<p>正在执行 " . count($statements) . " 条SQL语句...</p>\n";
    
    foreach ($statements as $i => $statement) {
        if (trim($statement)) {
            try {
                $pdo->exec($statement);
                echo "<p style='color: green;'>✅ SQL " . ($i + 1) . " 执行成功</p>\n";
            } catch (PDOException $e) {
                // 忽略索引已存在等非关键错误
                if (strpos($e->getMessage(), 'Duplicate key name') !== false) {
                    echo "<p style='color: blue;'>ℹ️ SQL " . ($i + 1) . " 索引已存在，跳过</p>\n";
                } elseif (strpos($e->getMessage(), 'Duplicate entry') !== false) {
                    echo "<p style='color: blue;'>ℹ️ SQL " . ($i + 1) . " 数据已存在，跳过</p>\n";
                } else {
                    echo "<p style='color: orange;'>⚠️ SQL " . ($i + 1) . " 错误: " . $e->getMessage() . "</p>\n";
                }
            }
        }
    }
    
    // 验证表是否创建成功
    $tablesStmt = $pdo->query("SHOW TABLES FROM annic_users");
    $tables = $tablesStmt->fetchAll(PDO::FETCH_COLUMN);
    $tablesStmt = null; // 释放语句资源
    
    echo "<h3>数据库表列表:</h3>\n";
    echo "<ul>\n";
    foreach ($tables as $table) {
        echo "<li style='color: green;'>✅ $table</li>\n";
    }
    echo "</ul>\n";
    
    // 检查测试用户
    $pdo->exec("USE annic_users");
    $countStmt = $pdo->query("SELECT COUNT(*) FROM users");
    $userCount = $countStmt->fetchColumn();
    $countStmt = null; // 释放语句资源
    echo "<p><strong>用户数量:</strong> $userCount</p>\n";
    
    if ($userCount > 0) {
        $usersStmt = $pdo->query("SELECT username, email, member_level, email_verified FROM users");
        $users = $usersStmt->fetchAll();
        $usersStmt = null; // 释放语句资源
        
        echo "<h3>测试用户:</h3>\n";
        echo "<ul>\n";
        foreach ($users as $user) {
            $level = ['免费版', '高级版', '企业版'][$user['member_level']] ?? '未知';
            $verified = $user['email_verified'] ? '✅' : '❌';
            echo "<li>{$user['username']} ({$user['email']}) - {$level} {$verified}</li>\n";
        }
        echo "</ul>\n";
    }
    
    echo "<h2 style='color: green;'>🎉 数据库初始化完成！</h2>\n";
    echo "<p><a href='test.php'>测试系统功能</a> | <a href='index.php'>返回首页</a></p>\n";
    
} catch (PDOException $e) {
    echo "<p style='color: red;'>❌ 数据库连接失败: " . $e->getMessage() . "</p>\n";
    echo "<p><strong>请检查:</strong></p>\n";
    echo "<ul>\n";
    echo "<li>MySQL 服务是否启动</li>\n";
    echo "<li>用户名密码是否正确</li>\n";
    echo "<li>是否有创建数据库的权限</li>\n";
    echo "</ul>\n";
}
?>