from PIL import ImageGrab
import time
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
# 示例：截取屏幕(100,100)到(500,500)区域
capture_screen("screenshot.png", bbox=(270, 0, 810, 830))
