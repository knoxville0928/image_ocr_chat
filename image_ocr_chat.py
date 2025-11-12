import requests
import json
import os
from typing import List, Dict, Optional
import sys

# 导入现有的OCR功能
from textRecognition import extract_text_from_image

# 从deepseek_chat.py导入DeepSeekChat类
from deepseek_chat import DeepSeekChat

# 导入自动粘贴功能
from auto_paste_tool import reliable_auto_paste

def main():
    # 固定图片路径和OCR方法
    image_path = 'screenshot.png'
    ocr_method = 'easyocr'
    
    # 检查是否需要自动粘贴功能
    enable_paste = '--paste' in sys.argv
    
    print(f"正在处理图片: {image_path}")
    print(f"使用OCR方法: {ocr_method}")
    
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
    
    # 将提取的文本发送给LLM进行提问
    prompt = f"请分析以下从图片中提取的文本内容：\n\n{extracted_text}\n\n请总结这段文本的主要内容。"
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