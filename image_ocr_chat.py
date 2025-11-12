import requests
import json
import os
from typing import List, Dict, Optional
import sys

# 导入现有的OCR功能
from textRecognition import extract_text_from_image, TESSERACT_AVAILABLE, PADDLE_AVAILABLE

# 从deepseek_chat.py导入DeepSeekChat类
from deepseek_chat import DeepSeekChat

def main():
    # 获取命令行参数或使用默认值
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        image_path = 'screenshot.png'
    
    if len(sys.argv) > 2:
        ocr_method = sys.argv[2]
    else:
        ocr_method = 'easyocr'
    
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
    except Exception as e:
        print(f"与DeepSeek通信时出错: {e}")

if __name__ == "__main__":
    main()