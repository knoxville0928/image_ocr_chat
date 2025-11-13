import easyocr
import time
import os
import urllib.request
import ssl
import difflib


def extract_text_from_image(image_path, ocr_method='easyocr'):
    """从图片中提取文本"""
    # 检查图片文件是否存在
    if not os.path.exists(image_path):
        print(f"错误：图片文件 {image_path} 不存在")
        return ""
    
    # 固定使用easyocr方法
    return _extract_with_easyocr(image_path)


def setup_easyocr():
    """初始化EasyOCR阅读器"""
    try:
        # 创建不验证 SSL 的上下文来解决证书问题
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        # 临时修改全局 SSL 默认上下文
        original_context = ssl._create_default_https_context
        ssl._create_default_https_context = lambda: ssl_context
        
        # 支持中文和英文
        reader = easyocr.Reader(['ch_sim', 'en'])
        
        # 恢复原始 SSL 上下文
        ssl._create_default_https_context = original_context
        
        return reader
    except Exception as e:
        print(f"初始化EasyOCR阅读器失败: {e}")
        return None


def extract_text_easyocr(reader, image_path):
    """使用EasyOCR提取文字"""
    try:
        # 识别文字
        results = reader.readtext(image_path)
        # 合并所有识别结果
        text = ' '.join([result[1] for result in results])
        return text.strip()
    except Exception as e:
        print(f"EasyOCR识别出错: {e}")
        return ""


def compare_images_with_easyocr(image1_path, image2_path):
    """使用EasyOCR对比图片文字相似度"""
    reader = setup_easyocr()
    
    if reader is None:
        print("无法初始化EasyOCR阅读器")
        return 0.0, "", ""
    
    text1 = extract_text_easyocr(reader, image1_path)
    text2 = extract_text_easyocr(reader, image2_path)
    
    print(f"图片1文字: {text1}")
    print(f"图片2文字: {text2}")
    
    if not text1 and not text2:
        similarity = 1.0  # 如果两张图片都没有文字，认为完全相同
    elif not text1 or not text2:
        similarity = 0.0  # 如果只有一张图片有文字，认为完全不同
    else:
        similarity = difflib.SequenceMatcher(None, text1, text2).ratio()
    
    print(f"相似度: {similarity:.4f}")
    
    return similarity, text1, text2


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