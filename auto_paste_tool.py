import pyautogui
import pyperclip
import time
import platform

def reliable_auto_paste(text, wait_time=5):
    """
    更可靠的自动粘贴函数，支持跨平台
    """
    try:
        # 复制文本
        pyperclip.copy(text)
        print(f"文本已复制到剪贴板")
        
        # 给用户时间切换窗口
        print(f"请在 {wait_time} 秒内切换到目标应用...")
        for i in range(wait_time, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        # 根据操作系统选择合适的粘贴快捷键
        system = platform.system().lower()
        if system == 'darwin':  # macOS
            pyautogui.hotkey('command', 'v')
        else:  # Windows/Linux
            pyautogui.hotkey('ctrl', 'v')
        print("粘贴完成！")
        
        return True
        
    except Exception as e:
        print(f"操作失败: {e}")
        return False

# 使用示例
if __name__ == "__main__":
    message = "这是一条测试消息"
    reliable_auto_paste(message)