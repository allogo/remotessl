<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Annic - 专业远程终端服务</title>
    <meta name="description" content="Annic 提供安全、快速、可靠的远程终端访问服务，支持多平台，适合开发者和企业使用。">
    <meta name="keywords" content="远程终端,SSH,开发工具,云服务,Annic">
    
    <link rel="stylesheet" href="assets/css/main.css">
    <link rel="icon" href="assets/images/favicon.ico">
    
    <!-- Open Graph -->
    <meta property="og:title" content="Annic - 专业远程终端服务">
    <meta property="og:description" content="安全、快速、可靠的远程终端访问服务">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://annic.com">
    
    <!-- 预加载关键资源 -->
    <link rel="preload" href="assets/css/main.css" as="style">
    <link rel="preload" href="assets/js/main.js" as="script">
</head>
<body>
    <!-- 导航栏 -->
    <nav class="navbar">
        <div class="nav-container">
            <div class="logo">Annic</div>
            
            <ul class="nav-menu">
                <li><a href="#home" class="nav-link">首页</a></li>
                <li><a href="#features" class="nav-link">功能</a></li>
                <li><a href="#pricing" class="nav-link">定价</a></li>
                <li><a href="#docs" class="nav-link">文档</a></li>
                <li><a href="#contact" class="nav-link">联系</a></li>
            </ul>
            
            <div class="auth-buttons">
                <button id="loginBtn" class="btn btn-outline">登录</button>
                <button id="registerBtn" class="btn btn-primary">注册</button>
            </div>
        </div>
    </nav>

    <!-- Hero区域 -->
    <section id="home" class="hero">
        <div class="hero-container">
            <h1>专业的远程终端服务</h1>
            <p>Annic 为开发者和企业提供安全、快速、可靠的远程终端访问。支持多平台，随时随地连接您的服务器。</p>
            
            <div class="hero-buttons">
                <button id="freeTrialBtn" class="btn btn-hero btn-white">免费试用</button>
                <a href="#features" class="btn btn-hero btn-glass">了解更多</a>
            </div>
        </div>
    </section>

    <!-- 功能特性区域 -->
    <section id="features" class="features">
        <div class="container">
            <div class="section-title">
                <h2>为什么选择 Annic？</h2>
                <p>我们专注于提供最佳的远程终端体验，让您的工作更高效、更安全</p>
            </div>
            
            <div class="features-grid">
                <div class="feature-card">
                    <div class="feature-icon">🛡️</div>
                    <h3>安全可靠</h3>
                    <p>采用端到端加密，保护您的数据传输安全。支持多种认证方式，确保只有授权用户才能访问。</p>
                </div>
                
                <div class="feature-card">
                    <div class="feature-icon">⚡</div>
                    <h3>极速连接</h3>
                    <p>全球多节点部署，智能路由选择，确保您获得最低延迟的连接体验。</p>
                </div>
                
                <div class="feature-card">
                    <div class="feature-icon">📱</div>
                    <h3>多平台支持</h3>
                    <p>支持 Web、macOS、iOS、Android 等多个平台，随时随地访问您的服务器。</p>
                </div>
                
                <div class="feature-card">
                    <div class="feature-icon">🎨</div>
                    <h3>美观界面</h3>
                    <p>现代化的用户界面设计，支持主题定制，让您的工作环境更加舒适。</p>
                </div>
                
                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <h3>使用统计</h3>
                    <p>详细的使用数据统计，帮助您了解和优化工作效率。</p>
                </div>
                
                <div class="feature-card">
                    <div class="feature-icon">🚀</div>
                    <h3>企业级服务</h3>
                    <p>提供企业级的技术支持和服务保障，满足您的业务需求。</p>
                </div>
            </div>
        </div>
    </section>

    <!-- 定价区域 -->
    <section id="pricing" class="pricing">
        <div class="container">
            <div class="section-title">
                <h2>选择适合您的套餐</h2>
                <p>从个人开发者到大型企业，我们都有合适的解决方案</p>
            </div>
            
            <div class="pricing-grid">
                <!-- 免费版 -->
                <div class="pricing-card">
                    <div class="plan-name">免费版</div>
                    <div class="plan-price">¥0</div>
                    <div class="plan-period">永久免费</div>
                    
                    <ul class="plan-features">
                        <li>每日 60 分钟使用时长</li>
                        <li>基础 Web 终端</li>
                        <li>标准技术支持</li>
                        <li>基本使用统计</li>
                    </ul>
                    
                    <button class="btn btn-outline btn-full upgrade-btn" data-plan="free">
                        开始使用
                    </button>
                </div>
                
                <!-- 高级版 -->
                <div class="pricing-card featured">
                    <div class="plan-name">高级版</div>
                    <div class="plan-price">¥19.9</div>
                    <div class="plan-period">每月</div>
                    
                    <ul class="plan-features">
                        <li>每日 8 小时使用时长</li>
                        <li>全平台客户端</li>
                        <li>优先技术支持</li>
                        <li>详细使用分析</li>
                        <li>自定义主题</li>
                        <li>文件传输功能</li>
                    </ul>
                    
                    <button class="btn btn-primary btn-full upgrade-btn" data-plan="premium">
                        立即升级
                    </button>
                </div>
                
                <!-- 企业版 -->
                <div class="pricing-card">
                    <div class="plan-name">企业版</div>
                    <div class="plan-price">¥99.9</div>
                    <div class="plan-period">每月</div>
                    
                    <ul class="plan-features">
                        <li>无限使用时长</li>
                        <li>专属客户经理</li>
                        <li>7×24 专业支持</li>
                        <li>高级安全控制</li>
                        <li>API 接口访问</li>
                        <li>私有化部署选项</li>
                        <li>团队管理功能</li>
                    </ul>
                    
                    <button class="btn btn-primary btn-full upgrade-btn" data-plan="enterprise">
                        联系销售
                    </button>
                </div>
            </div>
            
            <div style="text-align: center; margin-top: 2rem; color: #666;">
                <p>年付享受 8 折优惠 • 支持支付宝、微信支付 • 7天无理由退款</p>
            </div>
        </div>
    </section>

    <!-- 用户评价区域 -->
    <section class="testimonials" style="padding: 5rem 0; background: var(--light-color);">
        <div class="container">
            <div class="section-title">
                <h2>用户怎么说</h2>
                <p>来自全球开发者的真实反馈</p>
            </div>
            
            <div class="testimonials-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; margin-top: 3rem;">
                <div class="testimonial-card" style="background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);">
                    <p>"Annic 让我可以在任何地方访问我的服务器，界面美观，连接稳定。作为一名远程工作者，这个工具必不可少。"</p>
                    <div class="testimonial-author" style="margin-top: 1rem; font-weight: 600; color: var(--primary-color);">
                        - 张开发者，全栈工程师
                    </div>
                </div>
                
                <div class="testimonial-card" style="background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);">
                    <p>"我们团队使用 Annic 企业版管理多台服务器，统一的界面和强大的权限管理让运维工作轻松了很多。"</p>
                    <div class="testimonial-author" style="margin-top: 1rem; font-weight: 600; color: var(--primary-color);">
                        - 李运维，某互联网公司
                    </div>
                </div>
                
                <div class="testimonial-card" style="background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);">
                    <p>"移动端的体验也很棒，在地铁上就能处理紧急的服务器问题。客服响应也很及时。"</p>
                    <div class="testimonial-author" style="margin-top: 1rem; font-weight: 600; color: var(--primary-color);">
                        - 王同学，计算机专业
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- FAQ区域 -->
    <section class="faq" style="padding: 5rem 0; background: white;">
        <div class="container">
            <div class="section-title">
                <h2>常见问题</h2>
                <p>快速了解 Annic 的使用方法</p>
            </div>
            
            <div class="faq-list" style="max-width: 800px; margin: 3rem auto 0;">
                <div class="faq-item" style="margin-bottom: 1rem; border: 1px solid #eee; border-radius: 10px; overflow: hidden;">
                    <div class="faq-question" style="padding: 1.5rem; background: var(--light-color); font-weight: 600; cursor: pointer;">
                        如何开始使用 Annic？
                    </div>
                    <div class="faq-answer" style="padding: 1.5rem; color: #666;">
                        注册账号后，您可以立即开始使用免费版。下载对应平台的客户端，或直接使用 Web 版本连接您的服务器。
                    </div>
                </div>
                
                <div class="faq-item" style="margin-bottom: 1rem; border: 1px solid #eee; border-radius: 10px; overflow: hidden;">
                    <div class="faq-question" style="padding: 1.5rem; background: var(--light-color); font-weight: 600; cursor: pointer;">
                        支持哪些操作系统？
                    </div>
                    <div class="faq-answer" style="padding: 1.5rem; color: #666;">
                        Annic 支持连接到 Linux、macOS、Windows 等主流操作系统的服务器。客户端支持 Web、macOS、iOS、Android 等平台。
                    </div>
                </div>
                
                <div class="faq-item" style="margin-bottom: 1rem; border: 1px solid #eee; border-radius: 10px; overflow: hidden;">
                    <div class="faq-question" style="padding: 1.5rem; background: var(--light-color); font-weight: 600; cursor: pointer;">
                        数据传输是否安全？
                    </div>
                    <div class="faq-answer" style="padding: 1.5rem; color: #666;">
                        是的，我们使用端到端加密保护您的数据传输。所有连接都通过 SSL/TLS 加密，确保您的数据安全。
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- 页脚 -->
    <footer style="background: var(--dark-color); color: white; padding: 3rem 0; text-align: center;">
        <div class="container">
            <div class="logo" style="font-size: 2rem; margin-bottom: 1rem;">Annic</div>
            <p style="color: #ccc; margin-bottom: 2rem;">专业的远程终端服务平台</p>
            
            <div class="footer-links" style="display: flex; justify-content: center; gap: 2rem; margin-bottom: 2rem; flex-wrap: wrap;">
                <a href="#" style="color: #ccc; text-decoration: none;">使用条款</a>
                <a href="#" style="color: #ccc; text-decoration: none;">隐私政策</a>
                <a href="#" style="color: #ccc; text-decoration: none;">联系我们</a>
                <a href="#" style="color: #ccc; text-decoration: none;">API 文档</a>
            </div>
            
            <p style="color: #666; font-size: 0.9rem;">
                © 2024 Annic. All rights reserved. Made with ❤️ for developers.
            </p>
        </div>
    </footer>

    <script src="assets/js/main.js"></script>
    <script>
        // 添加调试和备用方案
        document.addEventListener('DOMContentLoaded', () => {
            console.log('DOM loaded, checking AnnicApp...');
            
            // 延迟检查AnnicApp是否正确初始化
            setTimeout(() => {
                if (typeof annicApp === 'undefined' || !annicApp) {
                    console.error('AnnicApp not initialized, creating fallback...');
                    
                    // 备用的简单事件绑定
                    const loginBtn = document.getElementById('loginBtn');
                    const registerBtn = document.getElementById('registerBtn');
                    
                    if (loginBtn) {
                        loginBtn.addEventListener('click', () => {
                            console.log('Login button clicked (fallback)');
                            if (annicApp && annicApp.showLoginModal) {
                                annicApp.showLoginModal();
                            } else {
                                alert('请刷新页面重试');
                            }
                        });
                    }
                    
                    if (registerBtn) {
                        registerBtn.addEventListener('click', () => {
                            console.log('Register button clicked (fallback)');
                            if (annicApp && annicApp.showRegisterModal) {
                                annicApp.showRegisterModal();
                            } else {
                                alert('请刷新页面重试');
                            }
                        });
                    }
                } else {
                    console.log('AnnicApp initialized successfully:', annicApp);
                }
            }, 500);
        });
    </script>
</body>
</html>