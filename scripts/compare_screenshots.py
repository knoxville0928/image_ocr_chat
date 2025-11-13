#!/usr/bin/env python3
"""对比新旧截图相似度脚本"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_ocr_chat.core.ocr import compare_images_with_easyocr

def main():
    """主函数"""
    # 定义新旧截图路径
    old_image_path = 'screenshot_old.png'
    new_image_path = 'screenshot_new.png'
    
    print("开始对比新旧截图相似度...")
    print("=" * 50)
    
    # 检查文件是否存在
    if not os.path.exists(old_image_path):
        print(f"错误：旧截图文件 {old_image_path} 不存在")
        return
    
    if not os.path.exists(new_image_path):
        print(f"错误：新截图文件 {new_image_path} 不存在")
        return
    
    # 对比图片相似度
    similarity, text1, text2 = compare_images_with_easyocr(old_image_path, new_image_path)
    
    print("=" * 50)
    
    # 根据相似度给出判断
    if similarity > 0.9:
        print("✅ 截图内容基本没有变化")
    elif similarity > 0.7:
        print("⚠️  截图内容有部分变化")
    elif similarity > 0.3:
        print("🔔 截图内容有较大变化")
    else:
        print("❌ 截图内容完全不同")
    
    print(f"最终相似度评分: {similarity:.2%}")

if __name__ == "__main__":
    main()