import easyocr
import time
import os
# 添加 urllib 相关导入来处理 SSL 问题
import urllib.request
import ssl


def extract_text_from_image(image_path, ocr_method='easyocr'):
    """从图片中提取文本"""
    # 检查图片文件是否存在
    if not os.path.exists(image_path):
        print(f"错误：图片文件 {image_path} 不存在")
        return ""
    
    # 固定使用easyocr方法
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


# 主程序
def main():
    image_path = 'screenshot.png'
    
    # 固定使用easyocr
    method = 'easyocr'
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