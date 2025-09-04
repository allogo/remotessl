// Annic 主站 JavaScript
class AnnicApp {
    constructor() {
        this.init();
        this.bindEvents();
    }

    init() {
        // 导航栏滚动效果
        this.initNavbar();
        
        // 检查登录状态
        this.checkAuthStatus();
        
        // 初始化页面动画
        this.initAnimations();
    }

    initNavbar() {
        const navbar = document.querySelector('.navbar');
        
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    initAnimations() {
        // 观察者API，用于元素进入视窗时添加动画
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in-up');
                }
            });
        }, observerOptions);

        // 观察所有需要动画的元素
        const animateElements = document.querySelectorAll('.feature-card, .pricing-card');
        animateElements.forEach(el => observer.observe(el));
    }

    bindEvents() {
        // 登录/注册按钮事件
        const loginBtn = document.getElementById('loginBtn');
        const registerBtn = document.getElementById('registerBtn');
        const logoutBtn = document.getElementById('logoutBtn');

        if (loginBtn) loginBtn.addEventListener('click', () => this.showLoginModal());
        if (registerBtn) registerBtn.addEventListener('click', () => this.showRegisterModal());
        if (logoutBtn) logoutBtn.addEventListener('click', () => this.logout());

        // 免费试用按钮
        const freeTrialBtn = document.getElementById('freeTrialBtn');
        if (freeTrialBtn) freeTrialBtn.addEventListener('click', () => this.startFreeTrial());

        // 升级按钮
        const upgradeButtons = document.querySelectorAll('.upgrade-btn');
        upgradeButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const plan = e.target.dataset.plan;
                this.upgradePlan(plan);
            });
        });
    }

    checkAuthStatus() {
        fetch('api/auth.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ action: 'get_profile' })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                this.showUserInterface(data.data);
            } else {
                this.showGuestInterface();
            }
        })
        .catch(() => this.showGuestInterface());
    }

    showUserInterface(user) {
        const authButtons = document.querySelector('.auth-buttons');
        if (authButtons) {
            authButtons.innerHTML = `
                <div class="user-menu">
                    <span>欢迎，${user.username}</span>
                    <a href="test.php" class="btn btn-outline">系统状态</a>
                    <button id="logoutBtn" class="btn btn-primary">退出</button>
                </div>
            `;
        }

        // 重新绑定退出按钮事件
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) logoutBtn.addEventListener('click', () => this.logout());
    }

    showGuestInterface() {
        const authButtons = document.querySelector('.auth-buttons');
        if (authButtons) {
            authButtons.innerHTML = `
                <button id="loginBtn" class="btn btn-outline">登录</button>
                <button id="registerBtn" class="btn btn-primary">注册</button>
            `;
        }

        // 重新绑定登录注册按钮事件
        const loginBtn = document.getElementById('loginBtn');
        const registerBtn = document.getElementById('registerBtn');
        if (loginBtn) loginBtn.addEventListener('click', () => this.showLoginModal());
        if (registerBtn) registerBtn.addEventListener('click', () => this.showRegisterModal());
    }

    showLoginModal() {
        const modal = this.createModal('登录 Annic', `
            <form id="loginForm">
                <div class="form-group">
                    <input type="email" id="loginEmail" placeholder="邮箱地址" required>
                </div>
                <div class="form-group">
                    <input type="password" id="loginPassword" placeholder="密码" required>
                </div>
                <button type="submit" class="btn btn-primary btn-full">登录</button>
                <p class="form-footer">
                    没有账号？<a href="#" onclick="annicApp.showRegisterModal()">立即注册</a>
                </p>
            </form>
        `);

        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.login();
        });
    }

    showRegisterModal() {
        const modal = this.createModal('注册 Annic', `
            <form id="registerForm">
                <div class="form-group">
                    <input type="text" id="registerFullName" placeholder="姓名" required>
                </div>
                <div class="form-group">
                    <input type="text" id="registerUsername" placeholder="用户名" required>
                </div>
                <div class="form-group">
                    <input type="email" id="registerEmail" placeholder="邮箱地址" required>
                </div>
                <div class="form-group">
                    <input type="password" id="registerPassword" placeholder="密码（至少6位）" required>
                </div>
                <button type="submit" class="btn btn-primary btn-full">注册</button>
                <p class="form-footer">
                    已有账号？<a href="#" onclick="annicApp.showLoginModal()">立即登录</a>
                </p>
            </form>
        `);

        document.getElementById('registerForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.register();
        });
    }

    createModal(title, content) {
        // 移除现有模态框
        const existingModal = document.querySelector('.modal-overlay');
        if (existingModal) {
            existingModal.remove();
        }

        const modal = document.createElement('div');
        modal.className = 'modal-overlay';
        modal.innerHTML = `
            <div class="modal">
                <div class="modal-header">
                    <h3>${title}</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body">
                    ${content}
                </div>
            </div>
        `;

        document.body.appendChild(modal);

        // 绑定关闭事件
        modal.querySelector('.modal-close').addEventListener('click', () => {
            modal.remove();
        });

        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.remove();
            }
        });

        return modal;
    }

    async login() {
        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;

        try {
            const response = await fetch('api/auth.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    action: 'login',
                    email,
                    password
                })
            });

            const data = await response.json();
            
            if (data.success) {
                this.showMessage('登录成功！', 'success');
                document.querySelector('.modal-overlay').remove();
                // this.showUserInterface(data.user);
                
                // 跳转到仪表板
                setTimeout(() => {
                    window.location.href = 'dashboard.php';
                }, 1000);
            } else {
                this.showMessage(data.message, 'error');
            }
        } catch (error) {
            console.error('Login error:', error);
            this.showMessage(`登录网络错误：${error.message}`, 'error');
        }
    }

    async register() {
        const fullName = document.getElementById('registerFullName').value;
        const username = document.getElementById('registerUsername').value;
        const email = document.getElementById('registerEmail').value;
        const password = document.getElementById('registerPassword').value;

        try {
            const response = await fetch('api/auth.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    action: 'register',
                    full_name: fullName,
                    username,
                    email,
                    password
                })
            });

            const data = await response.json();
            
            if (data.success) {
                this.showMessage('注册成功！请查收验证邮件', 'success');
                document.querySelector('.modal-overlay').remove();
                this.showLoginModal();
            } else {
                this.showMessage(data.message, 'error');
            }
        } catch (error) {
            this.showMessage('网络错误，请重试', 'error');
        }
    }

    async logout() {
        try {
            const response = await fetch('api/auth.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ action: 'logout' })
            });

            const data = await response.json();
            
            if (data.success) {
                this.showMessage('已退出登录', 'success');
                this.showGuestInterface();
                setTimeout(() => {
                    window.location.href = 'index.php';
                }, 1000);
            }
        } catch (error) {
            this.showMessage('退出失败，请重试', 'error');
        }
    }

    startFreeTrial() {
        // 检查是否已登录
        if (document.querySelector('.user-menu')) {
            window.location.href = 'dashboard.php';
        } else {
            this.showRegisterModal();
        }
    }

    upgradePlan(plan) {
        // 这里实现支付逻辑
        this.showMessage(`即将跳转到 ${plan} 套餐支付页面...`, 'info');
        
        setTimeout(() => {
            window.location.href = `payment.php?plan=${plan}`;
        }, 1500);
    }

    showMessage(message, type = 'info') {
        // 移除现有消息
        const existingMessage = document.querySelector('.message');
        if (existingMessage) {
            existingMessage.remove();
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.textContent = message;

        // 优先显示在模态框中，否则显示在页面顶部
        const modal = document.querySelector('.modal-body');
        if (modal) {
            modal.insertBefore(messageDiv, modal.firstChild);
        } else {
            document.body.appendChild(messageDiv);
            // 添加固定定位样式
            messageDiv.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 3000;
                min-width: 300px;
                max-width: 90%;
            `;
        }

        // 3秒后自动移除
        setTimeout(() => {
            messageDiv.remove();
        }, 3000);
    }

    // 仪表板相关方法
    initDashboard() {
        if (!document.querySelector('.dashboard')) return;

        this.loadUsageStats();
        this.loadQuotaInfo();
    }

    async loadUsageStats() {
        try {
            const response = await fetch('api/usage.php?action=stats');
            const data = await response.json();
            
            if (data.success) {
                this.updateStatsDisplay(data.data);
            }
        } catch (error) {
            console.error('加载统计数据失败:', error);
        }
    }

    async loadQuotaInfo() {
        try {
            const response = await fetch('api/auth.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ action: 'check_quota' })
            });

            const data = await response.json();
            
            if (data.success) {
                this.updateQuotaDisplay(data.data);
            }
        } catch (error) {
            console.error('加载配额信息失败:', error);
        }
    }

    updateStatsDisplay(stats) {
        // 更新今日使用
        const todayMinutes = document.getElementById('todayMinutes');
        if (todayMinutes) {
            todayMinutes.textContent = `${stats.today.total_minutes || 0} 分钟`;
        }

        // 更新本月使用
        const monthMinutes = document.getElementById('monthMinutes');
        if (monthMinutes) {
            monthMinutes.textContent = `${stats.this_month.total_minutes || 0} 分钟`;
        }

        // 更新总使用
        const totalMinutes = document.getElementById('totalMinutes');
        if (totalMinutes) {
            totalMinutes.textContent = `${stats.total.total_minutes || 0} 分钟`;
        }
    }

    updateQuotaDisplay(quota) {
        const quotaBar = document.querySelector('.quota-fill');
        const quotaText = document.getElementById('quotaText');
        
        if (quota.quota_limit === -1) {
            // 无限制
            if (quotaBar) quotaBar.style.width = '100%';
            if (quotaText) quotaText.textContent = `今日已使用 ${quota.daily_usage} 分钟（无限制）`;
        } else {
            const percentage = (quota.daily_usage / quota.quota_limit) * 100;
            if (quotaBar) quotaBar.style.width = `${Math.min(percentage, 100)}%`;
            if (quotaText) {
                quotaText.textContent = `今日已使用 ${quota.daily_usage}/${quota.quota_limit} 分钟`;
            }
        }
    }
}

// 全局实例
let annicApp;

// DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    annicApp = new AnnicApp();
    
    // 如果是仪表板页面，初始化仪表板功能
    if (document.querySelector('.dashboard')) {
        annicApp.initDashboard();
    }
});

// 添加模态框和消息的CSS样式
const additionalStyles = `
<style>
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2000;
}

.modal {
    background: white;
    border-radius: 20px;
    width: 90%;
    max-width: 400px;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
    padding: 1.5rem 2rem;
    border-bottom: 1px solid #eee;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.modal-close {
    background: none;
    border: none;
    font-size: 1.5rem;
    cursor: pointer;
    color: #999;
}

.modal-body {
    padding: 2rem;
}

.form-group {
    margin-bottom: 1rem;
}

.form-group input {
    width: 100%;
    padding: 0.8rem;
    border: 2px solid #eee;
    border-radius: 10px;
    font-size: 1rem;
    transition: border-color 0.3s ease;
}

.form-group input:focus {
    outline: none;
    border-color: var(--primary-color);
}

.btn-full {
    width: 100%;
    margin-top: 1rem;
}

.form-footer {
    text-align: center;
    margin-top: 1rem;
    color: #666;
}

.form-footer a {
    color: var(--primary-color);
    text-decoration: none;
}

.message {
    position: fixed;
    top: 100px;
    right: 20px;
    padding: 1rem 1.5rem;
    border-radius: 10px;
    color: white;
    font-weight: 500;
    z-index: 3000;
    animation: slideInRight 0.3s ease;
}

.message-success {
    background: var(--success-color);
}

.message-error {
    background: var(--danger-color);
}

.message-info {
    background: var(--primary-color);
}

@keyframes slideInRight {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

.user-menu {
    display: flex;
    align-items: center;
    gap: 1rem;
}

.user-menu span {
    color: var(--dark-color);
    font-weight: 500;
}
</style>
`;

document.head.insertAdjacentHTML('beforeend', additionalStyles);