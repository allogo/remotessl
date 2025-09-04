#!/usr/bin/env python3
"""
RemoteSSL GUI Agent 调试版本
添加详细日志和错误处理
"""

import sys
import traceback
import logging

# 设置详细日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/remotessl_debug.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def check_dependencies():
    """检查所有依赖"""
    logger.info("检查依赖库...")
    
    required_modules = [
        ('rumps', 'rumps'),
        ('asyncio', 'asyncio'),
        ('websockets', 'websockets'),
        ('json', 'json'),
        ('requests', 'requests'),
        ('qrcode', 'qrcode'),
        ('PIL', 'Pillow')
    ]
    
    missing = []
    for module, package in required_modules:
        try:
            __import__(module)
            logger.info(f"✅ {module} - OK")
        except ImportError as e:
            logger.error(f"❌ {module} - 缺失: {e}")
            missing.append(package)
    
    if missing:
        logger.error(f"缺少依赖: {missing}")
        print(f"\n安装命令: pip3 install {' '.join(missing)}")
        return False
    
    logger.info("所有依赖检查完成")
    return True

def test_basic_gui():
    """测试基本 GUI 功能"""
    logger.info("测试基本 GUI...")
    
    try:
        import rumps
        
        # 创建简单的测试应用
        class TestApp(rumps.App):
            def __init__(self):
                super(TestApp, self).__init__("Test", title="🧪")
                self.menu = ["测试菜单项"]
                
            @rumps.clicked("测试菜单项")
            def test_click(self, sender):
                rumps.alert("测试成功！", "GUI 工作正常")
                rumps.quit_application()
        
        logger.info("创建测试应用...")
        app = TestApp()
        logger.info("测试应用创建成功")
        
        return app
        
    except Exception as e:
        logger.error(f"GUI 测试失败: {e}")
        logger.error(traceback.format_exc())
        return None

def main():
    """主函数"""
    print("🔍 RemoteSSL GUI 调试工具")
    print("=" * 40)
    
    logger.info("开始调试...")
    
    # 1. 检查 Python 版本
    python_version = sys.version
    logger.info(f"Python 版本: {python_version}")
    print(f"Python 版本: {python_version}")
    
    # 2. 检查依赖
    print("\n📦 检查依赖库...")
    if not check_dependencies():
        print("❌ 依赖检查失败，请安装缺失的库")
        return False
    
    print("✅ 依赖检查通过")
    
    # 3. 测试基础 GUI
    print("\n🖥️  测试 GUI 功能...")
    test_app = test_basic_gui()
    
    if test_app is None:
        print("❌ GUI 测试失败")
        return False
        
    print("✅ GUI 测试通过")
    print("\n🚀 启动测试应用...")
    print("请在菜单栏找到 🧪 图标并点击测试")
    
    try:
        test_app.run()
    except KeyboardInterrupt:
        print("\n👋 测试结束")
    except Exception as e:
        print(f"❌ 运行时错误: {e}")
        logger.error(traceback.format_exc())
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n✅ 调试完成，系统正常")
        else:
            print("\n❌ 发现问题，请查看日志")
            print("日志文件: /tmp/remotessl_debug.log")
    except Exception as e:
        print(f"❌ 致命错误: {e}")
        logger.error(traceback.format_exc())