#!/usr/bin/env python3
"""
修复 iOS fontWeight 兼容性问题的脚本
将 .font(.xxx).fontWeight(.yyy) 转换为 .font(.system(.xxx, weight: .yyy))
"""

import os
import re
import glob

def fix_font_weight_in_file(file_path):
    """修复单个文件中的 fontWeight 问题"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 匹配模式: .font(.xxx)\n.fontWeight(.yyy)
    pattern = r'\.font\(([^)]+)\)\s*\n\s*\.fontWeight\(([^)]+)\)'
    
    def replacement(match):
        font_size = match.group(1).strip()
        font_weight = match.group(2).strip()
        
        # 处理不同的字体大小格式
        if font_size.startswith('.'):
            # .caption, .body, .title 等
            return f'.font(.system({font_size}, weight: {font_weight}))'
        else:
            # .system(size: 14) 等
            if 'system' in font_size:
                # 已经是 system 字体，添加 weight 参数
                if 'design:' in font_size:
                    # 有 design 参数的情况
                    return f'.font(.system({font_size.replace("system(", "system(weight: " + font_weight + ", ")}))'
                else:
                    # 没有 design 参数的情况
                    return f'.font(.system({font_size.replace("system(", "system(weight: " + font_weight + ", ")}))'
            else:
                return f'.font(.system({font_size}, weight: {font_weight}))'
    
    content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
    
    # 如果内容有变化，写入文件
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 修复了 {file_path}")
        return True
    else:
        print(f"⭕ {file_path} 无需修复")
        return False

def main():
    # 查找所有 Swift 文件
    swift_files = glob.glob('Annic/*.swift')
    
    total_fixed = 0
    for file_path in swift_files:
        if fix_font_weight_in_file(file_path):
            total_fixed += 1
    
    print(f"\n🎉 修复完成！共修复了 {total_fixed} 个文件")

if __name__ == '__main__':
    main()