from PIL import ImageGrab
import time
import os

def capture_screen(output_path, bbox=None):
    """
    屏幕截图函数
    :param output_path: 保存路径
    :param bbox: 截图区域(left, top, right, bottom)
    """
    try:
        # 添加延迟避免截图不完整
        time.sleep(0.5)
        if bbox:
            img = ImageGrab.grab(bbox=bbox)
        else:
            img = ImageGrab.grab()
        img.save(output_path)
        return True
    except Exception as e:
        print(f"截图失败: {str(e)}")
        return False

def rename_screenshots():
    """重命名截图文件"""
    # 如果存在 screenshot_new.png，将其重命名为 screenshot_old.png
    if os.path.exists("screenshot_new.png"):
        if os.path.exists("screenshot_old.png"):
            os.remove("screenshot_old.png")
        os.rename("screenshot_new.png", "screenshot_old.png")
        print("已将 screenshot_new.png 重命名为 screenshot_old.png")