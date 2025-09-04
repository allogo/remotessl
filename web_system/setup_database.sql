-- Annic 用户系统数据库初始化脚本

CREATE DATABASE IF NOT EXISTS annic_users 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE annic_users;

-- 用户表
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
);

-- 使用统计表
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
);

-- 会话记录表
CREATE TABLE IF NOT EXISTS session_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_id VARCHAR(100) NOT NULL,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    duration_minutes INT DEFAULT 0,
    server_info VARCHAR(255) DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 插入测试数据
INSERT IGNORE INTO users (email, username, full_name, password_hash, member_level, email_verified) VALUES
('test@annic.com', 'testuser', '测试用户', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 1, TRUE),
('admin@annic.com', 'admin', '管理员', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 2, TRUE);

-- 插入测试使用数据
INSERT IGNORE INTO usage_statistics (user_id, usage_date, minutes_used, sessions_count) VALUES
(1, CURDATE(), 45, 3),
(1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 60, 2),
(1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 30, 1);

-- 创建索引（MySQL 5.7+ 不支持 IF NOT EXISTS，使用忽略错误的方式）
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_usage_user_date ON usage_statistics(user_id, usage_date);
CREATE INDEX idx_sessions_user ON session_logs(user_id, start_time);

SHOW TABLES;