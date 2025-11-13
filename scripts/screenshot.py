#!/usr/bin/env python3
"""截图脚本"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_ocr_chat.core.screenshot import capture_screen, rename_screenshots

def main():
    """主函数"""
    # 重命名现有截图文件
    rename_screenshots()
    
    # 截取新截图并保存为 screenshot_new.png
    capture_screen("screenshot_new.png", bbox=(270, 0, 810, 830))
    print("新截图已保存为 screenshot_new.png")

if __name__ == "__main__":
    main()