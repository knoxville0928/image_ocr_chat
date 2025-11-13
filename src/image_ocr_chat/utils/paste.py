import pyautogui
import keyboard
import pyperclip
import time

def reliable_auto_paste(text):
    """
    可靠的自动粘贴功能
    :param text: 要粘贴的文本
    """
    try:
        # 粘贴前倒计时
        print("准备自动粘贴，请在5秒内切换到目标应用...")
        for i in range(5, 0, -1):
            print(f"倒计时: {i}秒")
            time.sleep(1)
        
        print("开始粘贴...")
        
        # 将文本复制到剪贴板
        pyperclip.copy(text)
        print("文本已复制到剪贴板")
        
        # 等待剪贴板操作完成
        time.sleep(0.5)
        
        # 模拟Ctrl+V粘贴
        pyautogui.hotkey('ctrl', 'v')
        print("已执行粘贴操作")
        
        # 等待粘贴完成
        time.sleep(0.5)
        
        # 按下回车键确认
        pyautogui.press('enter')
        print("已按下回车键确认")
        
        return True
    except Exception as e:
        print(f"自动粘贴失败: {e}")
        return False