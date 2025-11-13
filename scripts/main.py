#!/usr/bin/env python3
"""主程序入口"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_ocr_chat.core.ocr import extract_text_from_image, compare_images_with_easyocr
from image_ocr_chat.core.chat import DeepSeekChat
from image_ocr_chat.core.prompts import get_prompt, get_preset_prompt, list_prompts
from image_ocr_chat.utils.paste import reliable_auto_paste

def main():
    """主函数"""
    # 固定图片路径和OCR方法
    image_path = 'screenshot_new.png'
    old_image_path = 'screenshot_old.png'
    ocr_method = 'easyocr'
    
    # 检查是否需要自动粘贴功能
    enable_paste = '--paste' in sys.argv
    
    print(f"正在处理图片: {image_path}")
    print(f"使用OCR方法: {ocr_method}")
    
    # 检查是否存在旧截图，如果存在则进行相似度判断
    if os.path.exists(old_image_path):
        print("检测到旧截图，正在进行相似度判断...")
        similarity, text1, text2 = compare_images_with_easyocr(old_image_path, image_path)
        
        if similarity > 0.9:
            print("\n" + "="*50)
            print("⚠️  截图内容相似度大于0.9，内容基本没有变化")
            print("跳过AI提问，程序结束")
            return
        else:
            print(f"截图内容有变化，相似度: {similarity:.4f}，继续执行后续任务")
            print("\n" + "="*50)
    else:
        print("未找到旧截图，直接执行OCR识别")
        print("\n" + "="*50)
    
    # 从图片中提取文本
    extracted_text = extract_text_from_image(image_path, ocr_method)
    
    if not extracted_text:
        print("未能从图片中提取到文本，程序退出")
        return
    
    print(f"\n提取到的文本内容:\n{extracted_text}")
    print("\n" + "="*50)
    
    # 初始化DeepSeek聊天客户端
    try:
        chat = DeepSeekChat()
        print("已连接到DeepSeek API")
    except Exception as e:
        print(f"连接DeepSeek API失败: {e}")
        return
    
    # 使用prompt管理模块生成提问内容（微信聊天风格）
    prompt = get_prompt("wechat_summary", text=extracted_text)
    print(f"\n发送给DeepSeek的提示:\n{prompt}")
    print("\n" + "="*50)
    
    try:
        response = chat.chat(prompt)
        print(f"\nDeepSeek的回复:\n{response}")
        
        # 如果启用自动粘贴功能，则将回复内容粘贴到目标应用
        if enable_paste:
            print("\n" + "="*50)
            print("准备自动粘贴DeepSeek的回复...")
            reliable_auto_paste(response)
        
    except Exception as e:
        print(f"与DeepSeek通信时出错: {e}")

if __name__ == "__main__":
    main()