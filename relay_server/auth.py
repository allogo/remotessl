import hashlib
import hmac
import secrets
import time
import jwt
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet
import json

class SecurityManager:
    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.fernet_key = Fernet.generate_key()
        self.fernet = Fernet(self.fernet_key)
        
        # 会话管理
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.failed_attempts: Dict[str, int] = {}
        self.blocked_ips: Dict[str, float] = {}
        
        # 安全配置
        self.max_failed_attempts = 5
        self.block_duration = 300  # 5 分钟
        self.session_timeout = 3600  # 1 小时
        
    def generate_agent_credentials(self) -> tuple[str, str]:
        """生成安全的 Agent 凭据"""
        # 生成更安全的 ID（包含时间戳和随机数）
        timestamp = str(int(time.time()))
        random_part = secrets.token_urlsafe(8)
        agent_id = f"{timestamp[-4:]}-{random_part}"
        
        # 生成强密码
        password = secrets.token_urlsafe(24)
        
        return agent_id, password
        
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple[str, str]:
        """安全的密码哈希"""
        if salt is None:
            salt = secrets.token_urlsafe(16)
        
        # 使用 PBKDF2 进行密码哈希
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 100k 次迭代
        )
        
        return password_hash.hex(), salt
        
    def verify_password(self, password: str, password_hash: str, salt: str) -> bool:
        """验证密码"""
        computed_hash, _ = self.hash_password(password, salt)
        return hmac.compare_digest(password_hash, computed_hash)
        
    def generate_session_token(self, agent_id: str, client_ip: str) -> str:
        """生成会话令牌"""
        payload = {
            'agent_id': agent_id,
            'client_ip': client_ip,
            'issued_at': time.time(),
            'expires_at': time.time() + self.session_timeout
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm='HS256')
        
        # 存储会话
        self.active_sessions[token] = payload
        
        return token
        
    def validate_session_token(self, token: str, client_ip: str) -> Optional[Dict[str, Any]]:
        """验证会话令牌"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            # 检查会话是否存在
            if token not in self.active_sessions:
                return None
                
            # 检查是否过期
            if time.time() > payload['expires_at']:
                self.revoke_session(token)
                return None
                
            # 检查 IP 地址
            if payload['client_ip'] != client_ip:
                return None
                
            return payload
            
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
            
    def revoke_session(self, token: str):
        """撤销会话"""
        if token in self.active_sessions:
            del self.active_sessions[token]
            
    def encrypt_message(self, message: str) -> str:
        """加密消息"""
        return self.fernet.encrypt(message.encode()).decode()
        
    def decrypt_message(self, encrypted_message: str) -> str:
        """解密消息"""
        return self.fernet.decrypt(encrypted_message.encode()).decode()
        
    def is_ip_blocked(self, client_ip: str) -> bool:
        """检查 IP 是否被阻止"""
        if client_ip in self.blocked_ips:
            if time.time() - self.blocked_ips[client_ip] < self.block_duration:
                return True
            else:
                # 解除阻止
                del self.blocked_ips[client_ip]
                
        return False
        
    def record_failed_attempt(self, client_ip: str):
        """记录失败尝试"""
        self.failed_attempts[client_ip] = self.failed_attempts.get(client_ip, 0) + 1
        
        if self.failed_attempts[client_ip] >= self.max_failed_attempts:
            # 阻止 IP
            self.blocked_ips[client_ip] = time.time()
            self.failed_attempts[client_ip] = 0
            
    def record_successful_attempt(self, client_ip: str):
        """记录成功尝试"""
        if client_ip in self.failed_attempts:
            del self.failed_attempts[client_ip]
            
    def cleanup_expired_sessions(self):
        """清理过期会话"""
        current_time = time.time()
        expired_tokens = []
        
        for token, session_data in self.active_sessions.items():
            if current_time > session_data['expires_at']:
                expired_tokens.append(token)
                
        for token in expired_tokens:
            del self.active_sessions[token]
            
    def get_security_stats(self) -> Dict[str, Any]:
        """获取安全统计信息"""
        return {
            'active_sessions': len(self.active_sessions),
            'blocked_ips': len(self.blocked_ips),
            'failed_attempts': len(self.failed_attempts),
            'session_timeout': self.session_timeout
        }

class RateLimiter:
    def __init__(self, max_requests: int = 100, time_window: int = 3600):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests: Dict[str, list] = {}
        
    def is_allowed(self, client_id: str) -> bool:
        """检查是否允许请求"""
        current_time = time.time()
        
        if client_id not in self.requests:
            self.requests[client_id] = []
            
        # 清理过期请求
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if current_time - req_time < self.time_window
        ]
        
        # 检查是否超过限制
        if len(self.requests[client_id]) >= self.max_requests:
            return False
            
        # 记录新请求
        self.requests[client_id].append(current_time)
        return True
        
    def cleanup(self):
        """清理过期数据"""
        current_time = time.time()
        clients_to_remove = []
        
        for client_id, req_times in self.requests.items():
            # 清理过期请求
            self.requests[client_id] = [
                req_time for req_time in req_times
                if current_time - req_time < self.time_window
            ]
            
            # 如果没有活动请求，删除客户端
            if not self.requests[client_id]:
                clients_to_remove.append(client_id)
                
        for client_id in clients_to_remove:
            del self.requests[client_id]

class MessageValidator:
    @staticmethod
    def validate_agent_message(data: Dict[str, Any]) -> bool:
        """验证 Agent 消息格式"""
        required_fields = ['type']
        if not all(field in data for field in required_fields):
            return False
            
        message_type = data.get('type')
        
        if message_type == 'auth':
            return 'password' in data
        elif message_type == 'terminal_output':
            return 'client_id' in data and 'data' in data
        elif message_type == 'heartbeat':
            return True
            
        return False
        
    @staticmethod
    def validate_client_message(data: Dict[str, Any]) -> bool:
        """验证客户端消息格式"""
        required_fields = ['type']
        if not all(field in data for field in required_fields):
            return False
            
        message_type = data.get('type')
        
        if message_type == 'auth':
            return 'password' in data
        elif message_type == 'terminal_input':
            return 'data' in data
        elif message_type == 'resize':
            return 'cols' in data and 'rows' in data
            
        return False
        
    @staticmethod
    def sanitize_terminal_input(data: str) -> str:
        """清理终端输入数据"""
        # 移除潜在的恶意控制序列
        dangerous_sequences = [
            '\x1b[2J',  # 清屏
            '\x1b[H',   # 光标回到开始
            '\x1b[?25l', # 隐藏光标
        ]
        
        cleaned_data = data
        for seq in dangerous_sequences:
            cleaned_data = cleaned_data.replace(seq, '')
            
        # 限制长度
        if len(cleaned_data) > 1024:
            cleaned_data = cleaned_data[:1024]
            
        return cleaned_data