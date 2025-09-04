<?php
// 应用配置
define('APP_NAME', 'Annic');
define('APP_VERSION', '2.0');
define('BASE_URL', 'http://localhost/annic');

// 会员等级配置
define('MEMBER_FREE', 0);
define('MEMBER_PREMIUM', 1);
define('MEMBER_ENTERPRISE', 2);

// 使用配额（分钟）
define('FREE_QUOTA', 60);        // 免费用户每天60分钟
define('PREMIUM_QUOTA', 480);    // 高级用户每天8小时
define('ENTERPRISE_QUOTA', -1);   // 企业用户无限制

// 会员价格
define('PREMIUM_PRICE_MONTH', 19.9);
define('PREMIUM_PRICE_YEAR', 199.9);
define('ENTERPRISE_PRICE_MONTH', 99.9);
define('ENTERPRISE_PRICE_YEAR', 999.9);

// 安全配置
define('PASSWORD_MIN_LENGTH', 6);
define('SESSION_TIMEOUT', 3600); // 1小时

// JWT密钥
define('JWT_SECRET', 'your-secret-key-change-in-production');

// 邮件配置
define('SMTP_HOST', 'smtp.gmail.com');
define('SMTP_PORT', 587);
define('SMTP_USERNAME', 'your-email@gmail.com');
define('SMTP_PASSWORD', 'your-password');
?>