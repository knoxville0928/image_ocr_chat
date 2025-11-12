import easyocr
import time
import os
# 添加 urllib 相关导入来处理 SSL 问题
import urllib.request
import ssl
# 添加其他OCR库的导入
try:
    import pytesseract
    from PIL import Image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("pytesseract not found. Please install it using: pip install pytesseract")
    print("You also need to install Tesseract OCR engine:")
    print("  - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
    print("  - macOS: brew install tesseract")
    print("           If brew fails to install dependencies, try:")
    print("           brew tap --repair && brew update && brew install tesseract")
    print("  - Linux: sudo apt install tesseract-ocr")
    print("           sudo apt install tesseract-ocr-chi-sim (for Chinese support)")

try:
    from paddleocr import PaddleOCR
    PADDLE_AVAILABLE = True
except ImportError:
    PADDLE_AVAILABLE = False

def extract_text_from_image(image_path, ocr_method='easyocr'):
    """从图片中提取文本"""
    # 检查图片文件是否存在
    if not os.path.exists(image_path):
        print(f"错误：图片文件 {image_path} 不存在")
        return ""
    
    # 根据选择的方法调用不同的OCR引擎
    if ocr_method == 'easyocr':
        return _extract_with_easyocr(image_path)
    elif ocr_method == 'tesseract' and TESSERACT_AVAILABLE:
        return _extract_with_tesseract(image_path)
    elif ocr_method == 'paddle' and PADDLE_AVAILABLE:
        return _extract_with_paddleocr(image_path)
    else:
        if ocr_method != 'easyocr' and not (
            (ocr_method == 'tesseract' and TESSERACT_AVAILABLE) or 
            (ocr_method == 'paddle' and PADDLE_AVAILABLE)
        ):
            print(f"OCR方法 {ocr_method} 不可用，回退到EasyOCR")
        return _extract_with_easyocr(image_path)

def _extract_with_easyocr(image_path):
    """使用EasyOCR提取文本"""
    try:
        # 初始化 easyocr 阅读器（支持中文和英文）
        print("正在初始化 easyocr 阅读器...")
        # 创建不验证 SSL 的上下文来解决证书问题
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        # 临时修改全局 SSL 默认上下文
        original_context = ssl._create_default_https_context
        ssl._create_default_https_context = lambda: ssl_context
        
        reader = easyocr.Reader(['ch_sim', 'en'])
        
        # 恢复原始 SSL 上下文
        ssl._create_default_https_context = original_context
        
        # 读取图片并识别文本
        print("正在使用EasyOCR识别图片中的文本...")
        result = reader.readtext(image_path)
        
        # 提取所有识别到的文本
        all_text = []
        for detection in result:
            text = detection[1]  # 提取文本内容
            confidence = detection[2]  # 置信度
            all_text.append(text)
            print(f"文本: {text}, 置信度: {confidence:.2f}")
        
        # 打印所有文本（合并）
        combined_text = ' '.join(all_text)
        print(f"\n合并后的文本: {combined_text}")
        
        return combined_text
        
    except Exception as e:
        print(f"EasyOCR识别过程中出现错误: {e}")
        print("可能是网络问题导致模型下载失败，请检查网络连接后重试")
        return ""

def _extract_with_tesseract(image_path):
    """使用Tesseract OCR提取文本"""
    try:
        print("正在使用Tesseract OCR识别图片中的文本...")
        # 打开图像文件
        image = Image.open(image_path)
        
        # 使用tesseract进行OCR识别
        # 检查是否安装了中文语言包
        try:
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
        except pytesseract.TesseractError as e:
            if "Failed to load" in str(e) and "chi_sim" in str(e):
                print("警告: 未找到中文语言包，仅使用英文识别")
                text = pytesseract.image_to_string(image, lang='eng')
            else:
                raise e
        
        print(f"识别结果: {text}")
        return text
    except Exception as e:
        print(f"Tesseract OCR识别过程中出现错误: {e}")
        # 提供更具体的错误处理建议
        if "executable needs to be in PATH" in str(e):
            print("请确保已正确安装Tesseract OCR并将其添加到系统PATH中")
        elif "invalid literal for int() with base 10" in str(e):
            print("Tesseract版本可能过旧，请尝试升级到最新版本")
        return ""

def _extract_with_paddleocr(image_path):
    """使用PaddleOCR提取文本"""
    try:
        print("正在使用PaddleOCR识别图片中的文本...")
        # 初始化PaddleOCR
        ocr = PaddleOCR(use_angle_cls=True, lang='ch')
        
        # 进行OCR识别
        result = ocr.ocr(image_path, cls=True)
        
        # 提取文本
        all_text = []
        for line in result:
            for box, (text, confidence) in line:
                all_text.append(text)
                print(f"文本: {text}, 置信度: {confidence:.2f}")
        
        combined_text = ' '.join(all_text)
        print(f"\n合并后的文本: {combined_text}")
        return combined_text
    except Exception as e:
        print(f"PaddleOCR识别过程中出现错误: {e}")
        return ""

# 主程序
def main():
    image_path = 'screenshot.png'
    
    # 测试不同OCR方法
    # ocr_methods = ['easyocr']
    # ocr_methods = ['tesseract']
    ocr_methods = ['tesseract']  # Default to tesseract
    if TESSERACT_AVAILABLE:
        ocr_methods.append('tesseract')
    if PADDLE_AVAILABLE:
        ocr_methods.append('paddle')
    # Always add easyocr as fallback
    if 'easyocr' not in ocr_methods:
        ocr_methods.append('easyocr')
    
    for method in ocr_methods:
        print(f"\n{'='*20} 使用 {method.upper()} 进行OCR {'='*20}")
        # 尝试最多3次
        for attempt in range(3):
            print(f"\n=== 第 {attempt + 1} 次尝试 ===")
            result = extract_text_from_image(image_path, method)
            if result:
                print(f"{method}识别成功！")
                break
            else:
                if attempt < 2:  # 如果不是最后一次尝试
                    print("等待5秒后重试...")
                    time.sleep(5)
        else:
            print(f"使用{method}多次尝试后仍失败")

if __name__ == "__main__":
    main()