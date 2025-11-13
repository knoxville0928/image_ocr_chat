#!/usr/bin/env python3
"""Prompt管理脚本"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_ocr_chat.core.prompts import list_prompts, get_prompt, get_preset_prompt, add_prompt, remove_prompt

def main():
    """主函数"""
    print("Prompt 管理工具")
    print("=" * 50)
    
    # 列出所有可用的prompt模板
    prompts = list_prompts()
    print("当前可用的prompt模板:")
    for name, template in prompts.items():
        print(f"  {name}: {template[:50]}...")
    
    print("\n" + "=" * 50)
    
    # 测试prompt生成
    test_text = "这是一个测试文本，用于演示prompt功能。"
    
    print("测试prompt生成:")
    print("-" * 30)
    
    # 测试基础prompt
    for prompt_name in prompts.keys():
        try:
            if prompt_name == "qa":
                generated_prompt = get_prompt(prompt_name, text=test_text, question="这段文本主要讲了什么？")
            elif prompt_name == "translation":
                generated_prompt = get_prompt(prompt_name, text=test_text, target_language="英语")
            else:
                generated_prompt = get_prompt(prompt_name, text=test_text)
            
            print(f"\n{prompt_name} prompt:")
            print(generated_prompt)
            print("-" * 30)
            
        except Exception as e:
            print(f"生成 {prompt_name} prompt 时出错: {e}")
    
    # 测试预设prompt
    print("\n测试预设prompt:")
    print("-" * 30)
    
    preset_names = ["quick_analysis", "detailed_analysis", "english_translation"]
    for preset_name in preset_names:
        try:
            generated_prompt = get_preset_prompt(preset_name, test_text)
            print(f"\n{preset_name} preset prompt:")
            print(generated_prompt)
            print("-" * 30)
        except Exception as e:
            print(f"生成 {preset_name} preset prompt 时出错: {e}")

if __name__ == "__main__":
    main()