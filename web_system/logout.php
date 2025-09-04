<?php
session_start();

// 销毁会话
session_destroy();

// 跳转回首页
header('Location: index.php?message=logout_success');
exit;
?>