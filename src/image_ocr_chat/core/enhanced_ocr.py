import easyocr
import cv2
import numpy as np
from PIL import Image, ImageDraw
import os
import ssl
import difflib
import re
from typing import List, Tuple, Dict, Optional


class EnhancedOCR:
    """增强版OCR，支持基于颜色的文本提取"""
    
    def __init__(self):
        self.reader = None
        self._setup_easyocr()
    
    def _setup_easyocr(self):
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
            self.reader = easyocr.Reader(['ch_sim', 'en'])
            
            # 恢复原始 SSL 上下文
            ssl._create_default_https_context = original_context
            
            print("增强版OCR初始化成功")
        except Exception as e:
            print(f"初始化EasyOCR阅读器失败: {e}")
            self.reader = None
    
    def extract_text_by_color(self, image_path: str, 
                            target_bg_colors: List[Tuple[int, int, int]] = None,
                            color_tolerance: int = 50,
                            min_text_length: int = 2) -> List[Dict]:
        """
        基于背景颜色提取文本
        
        Args:
            image_path: 图片路径
            target_bg_colors: 目标背景颜色列表 [(R,G,B), ...]
            color_tolerance: 颜色容差
            min_text_length: 最小文本长度
            
        Returns:
            提取的文本信息列表
        """
        if not self.reader:
            print("OCR阅读器未初始化")
            return []
        
        # 默认只提取对方消息背景颜色（灰色系）
        if target_bg_colors is None:
            target_bg_colors = [
                (237, 237, 237),  # 浅灰色（对方消息）
                (245, 245, 245),  # 更浅的灰色（对方消息变体）
                (240, 240, 240),  # 中浅灰色（对方消息变体）
                (250, 250, 250),  # 很浅的灰色（对方消息变体）
            ]
        
        try:
            # 读取图片
            image = cv2.imread(image_path)
            if image is None:
                print(f"无法读取图片: {image_path}")
                return []
            
            # 转换为RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 使用EasyOCR获取所有文本区域
            results = self.reader.readtext(image_path)
            
            filtered_results = []
            
            for (bbox, text, confidence) in results:
                if confidence < 0.5 or len(text.strip()) < min_text_length:
                    continue
                
                # 检查是否为有效消息（过滤时间、系统消息等）
                if not self._is_valid_message(text):
                    print(f"⏰ 跳过非消息内容: '{text}'")
                    continue
                
                # 获取文本区域的平均背景颜色
                bg_color = self._get_background_color(image_rgb, bbox)
                
                # 检查背景颜色是否匹配目标颜色
                match_result = self._color_matches(bg_color, target_bg_colors, color_tolerance)
                if match_result:
                    filtered_results.append({
                        'text': text.strip(),
                        'confidence': confidence,
                        'bbox': bbox,
                        'bg_color': bg_color,
                        'color_match': True
                    })
                    print(f"✅ 匹配文本: '{text}' (背景色: {bg_color}, 置信度: {confidence:.2f})")
                else:
                    # 显示详细的颜色匹配信息
                    print(f"❌ 跳过文本: '{text}' (背景色: {bg_color})")
                    for i, target_color in enumerate(target_bg_colors):
                        distance = self._color_distance(bg_color, target_color)
                        print(f"   目标{i+1}: {target_color}, 距离: {distance:.2f}, 容差: {color_tolerance}")
                    print()
            
            return filtered_results
            
        except Exception as e:
            print(f"基于颜色的文本提取失败: {e}")
            return []
    
    def _get_background_color(self, image: np.ndarray, bbox: List[Tuple[int, int]]) -> Tuple[int, int, int]:
        """获取文本区域的背景颜色"""
        try:
            # 将边界框转换为整数坐标
            x_coords = [int(point[0]) for point in bbox]
            y_coords = [int(point[1]) for point in bbox]
            
            x_min, x_max = min(x_coords), max(x_coords)
            y_min, y_max = min(y_coords), max(y_coords)
            
            # 扩展区域以获取背景色（文本周围）
            margin = 5
            x_min = max(0, x_min - margin)
            y_min = max(0, y_min - margin)
            x_max = min(image.shape[1], x_max + margin)
            y_max = min(image.shape[0], y_max + margin)
            
            # 获取区域的平均颜色
            region = image[y_min:y_max, x_min:x_max]
            avg_color = np.mean(region, axis=(0, 1))
            
            return tuple(int(c) for c in avg_color)
            
        except Exception as e:
            print(f"获取背景颜色失败: {e}")
            return (128, 128, 128)  # 默认灰色
    
    def _color_matches(self, color: Tuple[int, int, int], 
                      target_colors: List[Tuple[int, int, int]], 
                      tolerance: int) -> bool:
        """检查颜色是否匹配目标颜色"""
        for target_color in target_colors:
            if self._color_distance(color, target_color) <= tolerance:
                return True
        return False
    
    def _color_distance(self, color1: Tuple[int, int, int], 
                       color2: Tuple[int, int, int]) -> float:
        """计算两个颜色之间的欧几里得距离"""
        return np.sqrt(sum((a - b) ** 2 for a, b in zip(color1, color2)))
    
    def _is_time_text(self, text: str) -> bool:
        """
        检查文本是否为时间格式
        
        Args:
            text: 要检查的文本
            
        Returns:
            True如果是时间格式，False否则
        """
        text = text.strip()
        
        # 常见时间格式正则表达式
        time_patterns = [
            # HH:MM 格式 (15:21, 09:30, 23:59)
            r'^\d{1,2}:\d{2}$',
            # HH;MM 格式 (15;21, 09;30) - 用户提到的格式
            r'^\d{1,2};\d{2}$',
            # H:MM 格式 (9:30)
            r'^\d{1}:\d{2}$',
            # HH时MM分 格式 (15时21分)
            r'^\d{1,2}时\d{1,2}分$',
            # HH时MM 格式 (15时21)
            r'^\d{1,2}时\d{1,2}$',
            # MM月DD日 HH:MM 格式 (12月25日 15:21)
            r'^\d{1,2}月\d{1,2}日\s+\d{1,2}:\d{2}$',
            # YYYY-MM-DD HH:MM:SS 格式
            r'^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}$',
            # MM/DD HH:MM 格式
            r'^\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}$',
            # 今天/昨天 HH:MM 格式
            r'^(今天|昨天)\s+\d{1,2}:\d{2}$',
            # 星期X HH:MM 格式
            r'^星期[一二三四五六日]\s+\d{1,2}:\d{2}$',
        ]
        
        for pattern in time_patterns:
            if re.match(pattern, text):
                return True
        
        # 检查是否只包含时间和日期字符
        # 移除所有时间相关字符后，如果为空则认为是时间
        time_chars = re.sub(r'[0-9:;时分秒月日星期一二三四五六今天昨天\s]', '', text)
        if not time_chars:
            return True
        
        return False
    
    def _is_valid_message(self, text: str) -> bool:
        """
        检查文本是否为有效的聊天消息
        
        Args:
            text: 要检查的文本
            
        Returns:
            True如果是有效消息，False否则
        """
        text = text.strip()
        
        # 长度检查
        if len(text) < 2:
            return False
        
        # 检查是否为时间格式
        if self._is_time_text(text):
            return False
        
        # 检查是否为纯数字（可能是序号）
        if text.isdigit():
            return False
        
        # 检查是否为系统消息（如"撤回了一条消息"）
        system_messages = [
            '撤回了一条消息',
            '已撤回',
            '已删除',
            '消息已撤回',
            '消息已删除',
            '你撤回了一条消息',
            '对方撤回了一条消息',
            '[系统消息]',
            '[系统提示]',
        ]
        
        for sys_msg in system_messages:
            if sys_msg in text:
                return False
        
        # 检查是否只包含表情符号或特殊字符
        if len(re.sub(r'[^\w\s\u4e00-\u9fff]', '', text)) == 0:
            return False
        
        return True
    
    def extract_latest_messages(self, image_path: str, 
                              max_messages: int = 5) -> List[str]:
        """
        提取最新的消息（基于位置和颜色）
        
        Args:
            image_path: 图片路径
            max_messages: 最大消息数量
            
        Returns:
            消息文本列表
        """
        results = self.extract_text_by_color(image_path)
        
        if not results:
            return []
        
        # 按Y坐标排序（从下到上，获取最新消息）
        results.sort(key=lambda x: np.mean([point[1] for point in x['bbox']]), reverse=True)
        
        # 提取文本
        messages = []
        for result in results[:max_messages]:
            messages.append(result['text'])
        
        return messages
    
    def create_debug_image(self, image_path: str, output_path: str, 
                          results: List[Dict] = None):
        """创建调试图片，显示识别结果"""
        try:
            if results is None:
                results = self.extract_text_by_color(image_path)
            
            # 读取原图
            image = Image.open(image_path)
            draw = ImageDraw.Draw(image)
            
            # 绘制识别结果
            for result in results:
                bbox = result['bbox']
                color = 'green' if result['color_match'] else 'red'
                
                # 绘制边界框
                points = [(int(point[0]), int(point[1])) for point in bbox]
                draw.polygon(points, outline=color, width=2)
                
                # 绘制文本
                text_pos = (int(bbox[0][0]), int(bbox[0][1]) - 20)
                draw.text(text_pos, result['text'], fill=color)
            
            # 保存调试图片
            image.save(output_path)
            print(f"调试图片已保存: {output_path}")
            
        except Exception as e:
            print(f"创建调试图片失败: {e}")


def extract_text_with_color_filter(image_path: str, 
                                 target_bg_colors: List[Tuple[int, int, int]] = None,
                                 create_debug: bool = False) -> str:
    """
    使用颜色过滤提取文本的便捷函数（默认只提取对方消息）
    
    Args:
        image_path: 图片路径
        target_bg_colors: 目标背景颜色，如果为None则只提取对方消息
        create_debug: 是否创建调试图片
        
    Returns:
        提取的文本
    """
    ocr = EnhancedOCR()
    
    # 如果没有指定颜色，默认只提取对方消息
    if target_bg_colors is None:
        target_bg_colors = [
            (237, 237, 237),  # 浅灰色（对方消息）
            (245, 245, 245),  # 更浅的灰色（对方消息变体）
            (240, 240, 240),  # 中浅灰色（对方消息变体）
            (250, 250, 250),  # 很浅的灰色（对方消息变体）
        ]
    
    # 提取文本
    results = ocr.extract_text_by_color(image_path, target_bg_colors)
    
    # 创建调试图片
    if create_debug:
        debug_path = image_path.replace('.png', '_debug.png')
        ocr.create_debug_image(image_path, debug_path, results)
    
    # 合并文本
    texts = [result['text'] for result in results]
    return ' '.join(texts)


def extract_latest_wechat_messages(image_path: str, max_messages: int = 3) -> str:
    """
    提取微信最新消息的便捷函数（只提取对方消息）
    
    Args:
        image_path: 图片路径
        max_messages: 最大消息数量
        
    Returns:
        最新消息文本
    """
    ocr = EnhancedOCR()
    # 只提取对方消息的背景颜色
    target_colors = [
        (237, 237, 237),  # 浅灰色（对方消息）
        (245, 245, 245),  # 更浅的灰色（对方消息变体）
        (240, 240, 240),  # 中浅灰色（对方消息变体）
        (250, 250, 250),  # 很浅的灰色（对方消息变体）
    ]
    results = ocr.extract_text_by_color(image_path, target_colors)
    
    # 按Y坐标排序（从下到上，获取最新消息）
    results.sort(key=lambda x: np.mean([point[1] for point in x['bbox']]), reverse=True)
    
    # 提取文本
    messages = [result['text'] for result in results[:max_messages]]
    return ' '.join(messages)