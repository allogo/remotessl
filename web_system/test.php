<?php
// 简单的PHP测试文件，用于诊断502错误

// 显示所有错误
ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);

echo "<h1>PHP 测试页面</h1>";
echo "<p>当前时间: " . date('Y-m-d H:i:s') . "</p>";
echo "<p>PHP 版本: " . phpversion() . "</p>";

// 测试数据库连接
try {
    require_once 'config/database.php';
    $database = new Database();
    $connection = $database->getConnection();
    echo "<p style='color: green;'>✅ 数据库连接成功</p>";
    
    // 检查数据库表
    $tables = $connection->query("SHOW TABLES")->fetchAll(PDO::FETCH_COLUMN);
    if (empty($tables)) {
        echo "<p style='color: orange;'>⚠️ 数据库中没有表，需要初始化</p>";
        echo "<p><a href='init_database.php' style='color: blue;'>点击初始化数据库</a></p>";
    } else {
        echo "<p style='color: green;'>✅ 数据库表: " . implode(', ', $tables) . "</p>";
    }
} catch (Exception $e) {
    echo "<p style='color: red;'>❌ 数据库连接失败: " . $e->getMessage() . "</p>";
    if (strpos($e->getMessage(), 'Unknown database') !== false) {
        echo "<p style='color: blue;'>💡 需要创建数据库，<a href='init_database.php'>点击初始化</a></p>";
    }
}

// 测试文件包含
echo "<p>测试文件包含...</p>";
if (file_exists('includes/User.php')) {
    echo "<p style='color: green;'>✅ User.php 文件存在</p>";
    try {
        require_once 'includes/User.php';
        echo "<p style='color: green;'>✅ User.php 包含成功</p>";
    } catch (Exception $e) {
        echo "<p style='color: red;'>❌ User.php 包含失败: " . $e->getMessage() . "</p>";
    }
} else {
    echo "<p style='color: red;'>❌ User.php 文件不存在</p>";
}

echo "<p>✅ PHP 基础功能正常</p>";
?>