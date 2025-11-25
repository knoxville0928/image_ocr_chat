#!/usr/bin/env python3
"""微信自动助手主程序"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_ocr_chat.core.wechat_assistant import WeChatAutoAssistant


def main():
    """主函数"""
    print("=== 微信自动助手 ===")
    print("功能：自动监控微信聊天，检测新消息并生成AI回复")
    print("=" * 50)
    
    # 创建助手实例
    assistant = WeChatAutoAssistant()
    
    # 处理命令行参数
    if "--calibrate" in sys.argv:
        assistant.calibrate_positions()
        return
    
    if "--test" in sys.argv:
        assistant.test_coordinates()
        return
    
    # 询问是否需要校准坐标
    print("首次使用建议先校准坐标")
    print("是否需要校准坐标？(y/n)")
    if input().lower() == 'y':
        assistant.calibrate_positions()
    
    # 设置检查间隔
    check_interval = 3
    if "--interval" in sys.argv:
        try:
            idx = sys.argv.index("--interval")
            if idx + 1 < len(sys.argv):
                check_interval = int(sys.argv[idx + 1])
        except (ValueError, IndexError):
            pass
    
    print(f"检查间隔设置为: {check_interval}秒")
    print("\n使用说明：")
    print("1. 确保微信窗口处于活动状态")
    print("2. 将鼠标移动到屏幕角落可紧急停止")
    print("3. 按 Ctrl+C 可手动停止程序")
    print("=" * 50)
    
    # 开始监控
    try:
        assistant.monitor_wechat_chat(check_interval=check_interval)
    except KeyboardInterrupt:
        print("\n程序已退出")


if __name__ == "__main__":
    main()