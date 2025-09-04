#!/usr/bin/env python3
"""
创建预配置云服务器的版本
用户无需手动配置，直接连接到 cmd.nukienx.com
"""

import shutil
from pathlib import Path

def create_preconfigured_version():
    """创建预配置版本"""
    print("🔧 创建预配置云服务器版本...")
    
    # 读取原始 GUI Agent
    gui_agent_path = Path("gui_agent.py")
    if not gui_agent_path.exists():
        print("❌ gui_agent.py 不存在")
        return False
        
    content = gui_agent_path.read_text()
    
    # 修改默认服务器地址
    modified_content = content.replace(
        'self.relay_url = "ws://localhost:9000"',
        'self.relay_url = "wss://cmd.nukienx.com"'
    )
    
    # 创建预配置版本
    preconfigured_path = Path("gui_agent_cloud.py")
    preconfigured_path.write_text(modified_content)
    
    # 创建预配置构建脚本
    build_cloud_content = '''#!/usr/bin/env python3
"""
构建预配置云版本的 Mac 客户端
"""

import os
import shutil
from pathlib import Path
from build_app import AppBuilder

class CloudAppBuilder(AppBuilder):
    def __init__(self):
        super().__init__()
        self.app_name = "RemoteSSL-Cloud"
        self.bundle_id = "com.remotessl.cloud"
        
    def copy_source_files(self):
        """复制预配置的源文件"""
        resources_dir = self.app_dir / "Contents" / "Resources"
        
        # 使用云版本的 GUI Agent
        if Path("gui_agent_cloud.py").exists():
            shutil.copy2("gui_agent_cloud.py", resources_dir / "gui_agent.py")
            print("✅ 已复制预配置版本")
        else:
            print("❌ 预配置版本不存在")
            return
            
        # 复制其他文件
        files_to_copy = [
            "agent.py",
            "requirements_gui.txt"
        ]
        
        for file in files_to_copy:
            if Path(file).exists():
                shutil.copy2(file, resources_dir)
                print(f"✅ 已复制 {file}")
                
        # 创建预设配置说明
        readme_content = """🌐 RemoteSSL Cloud 版本

此版本已预配置连接到:
wss://cmd.nukienx.com

使用方法:
1. 启动应用后在菜单栏找到 🔗 图标
2. 点击 "生成新凭据"
3. 点击 "启动连接" 
4. 享受远程终端！

无需手动配置服务器地址！
"""
        
        readme_path = resources_dir / "README.txt"
        readme_path.write_text(readme_content)
        print("✅ 预设配置说明已创建")

if __name__ == "__main__":
    builder = CloudAppBuilder()
    builder.build()
    
    print("")
    print("🌐 云版本构建完成！")
    print("用户无需配置，直接连接到 cmd.nukienx.com")
'''
    
    build_cloud_path = Path("build_cloud_app.py")
    build_cloud_path.write_text(build_cloud_content)
    build_cloud_path.chmod(0o755)
    
    print("✅ 预配置版本创建完成")
    print("📁 生成文件:")
    print("   - gui_agent_cloud.py (预配置服务器)")
    print("   - build_cloud_app.py (云版本构建脚本)")
    print("")
    print("🚀 构建云版本:")
    print("   python3 build_cloud_app.py")
    
    return True

if __name__ == "__main__":
    create_preconfigured_version()