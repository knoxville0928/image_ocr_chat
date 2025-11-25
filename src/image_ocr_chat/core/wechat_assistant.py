import pyautogui
import time
import pyperclip
import numpy as np
from PIL import ImageGrab, Image
import cv2
import os
from typing import Tuple, Optional

from .ocr import extract_text_from_image
from .enhanced_ocr import EnhancedOCR, extract_latest_wechat_messages
from .chat import DeepSeekChat
from .prompts import get_prompt
from ..config import config


class WeChatAutoAssistant:
    def __init__(self, api_key: Optional[str] = None):
        """
        微信自动助手初始化
        
        Args:
            api_key: DeepSeek API密钥，如果为None则使用配置文件中的密钥
        """
        # 配置区域坐标（需要根据你的屏幕校准）
        self.chat_area = (500, 200, 1000, 800)  # 聊天区域 (left, top, right, bottom)
        self.input_box = (600, 850)  # 输入框坐标
        self.send_button = (900, 850)  # 发送按钮坐标
        self.new_msg_indicator = (400, 150)  # 新消息提示区域
        
        # 截图文件路径
        self.current_screenshot = "screenshot_new.png"
        self.previous_screenshot = "screenshot_old.png"
        
        # AI聊天客户端
        self.chat_client = DeepSeekChat(api_key or config.get_deepseek_api_key())
        
        # 增强版OCR
        self.enhanced_ocr = EnhancedOCR()
        
        # 消息记录系统
        self.all_detected_messages = []  # 存储所有检测到的消息
        self.processed_messages = []     # 存储已处理的消息
        self.max_history_size = 50       # 最大历史记录数量（增加以存储更多消息）
        
        # 安全设置
        pyautogui.FAILSAFE = True  # 启用安全模式（鼠标移到角落可紧急停止）
        
        print("微信自动助手初始化完成（包含增强版OCR和消息去重）")

    def calibrate_positions(self):
        """校准坐标位置"""
        print("=== 坐标校准模式 ===")
        print("请在5秒内将鼠标移到聊天区域左上角...")
        time.sleep(5)
        pos1 = pyautogui.position()
        print(f"位置1 (聊天区域左上角): {pos1}")
        
        print("请在5秒内将鼠标移到聊天区域右下角...")
        time.sleep(5)
        pos2 = pyautogui.position()
        print(f"位置2 (聊天区域右下角): {pos2}")
        
        print("请在5秒内将鼠标移到输入框位置...")
        time.sleep(5)
        pos3 = pyautogui.position()
        print(f"位置3 (输入框): {pos3}")
        
        # 更新坐标
        self.chat_area = (pos1.x, pos1.y, pos2.x, pos2.y)
        self.input_box = (pos3.x, pos3.y)
        self.send_button = (pos3.x + 300, pos3.y)  # 发送按钮在输入框右侧
        
        print(f"校准完成:")
        print(f"  聊天区域: {self.chat_area}")
        print(f"  输入框: {self.input_box}")
        print(f"  发送按钮: {self.send_button}")

    def capture_chat_area(self) -> Image.Image:
        """截取聊天区域"""
        screenshot = ImageGrab.grab(bbox=self.chat_area)
        return screenshot

    def save_screenshot(self, screenshot: Image.Image, filename: str):
        """保存截图到文件"""
        screenshot.save(filename)

    def detect_new_message(self, previous_screenshot: Image.Image) -> Tuple[bool, Image.Image]:
        """检测是否有新消息"""
        current_screenshot = self.capture_chat_area()
        
        # 保存当前截图用于后续处理
        self.save_screenshot(current_screenshot, self.current_screenshot)
        
        # 简单的像素差异检测
        diff = np.array(current_screenshot) - np.array(previous_screenshot)
        change_percentage = np.count_nonzero(diff) / diff.size
        
        # 如果变化超过1%，认为有新消息
        has_new_message = change_percentage > 0.01
        
        if has_new_message:
            print(f"检测到界面变化: {change_percentage:.4f}")
        
        return has_new_message, current_screenshot

    def add_detected_message(self, message: str):
        """添加检测到的消息到记录"""
        if not message or len(message.strip()) < 2:
            return
        
        message_clean = message.strip()
        
        # 检查是否已经存在于检测记录中
        for detected_msg in self.all_detected_messages:
            if message_clean == detected_msg:
                return  # 已存在，不重复添加
        
        # 添加到检测记录
        self.all_detected_messages.append(message_clean)
        
        # 保持历史记录大小
        if len(self.all_detected_messages) > self.max_history_size:
            self.all_detected_messages.pop(0)
        
        print(f"📝 检测到新消息: '{message_clean[:50]}...'")

    def is_new_message(self, message: str) -> bool:
        """检查是否为未处理的新消息"""
        if not message or len(message.strip()) < 2:
            return False
        
        message_clean = message.strip()
        
        # 首先添加到检测记录
        self.add_detected_message(message)
        
        # 检查是否已经处理过
        for processed_msg in self.processed_messages:
            if message_clean == processed_msg:
                print(f"⏭️ 消息已处理过，跳过: '{message_clean[:50]}...'")
                return False
        
        # 检查是否包含在已处理消息中（处理部分匹配的情况）
        for processed_msg in self.processed_messages:
            if message_clean in processed_msg or processed_msg in message_clean:
                print(f"⏭️ 消息内容已处理过，跳过: '{message_clean[:50]}...'")
                return False
        
        print(f"✅ 发现未处理的新消息: '{message_clean[:50]}...'")
        return True
    
    def add_processed_message(self, message: str):
        """添加已处理的消息到历史记录"""
        if not message:
            return
        
        message_clean = message.strip()
        self.processed_messages.append(message_clean)
        
        # 保持历史记录大小
        if len(self.processed_messages) > self.max_history_size:
            self.processed_messages.pop(0)
        
        print(f"消息已添加到历史记录: '{message_clean[:50]}...'")

    def extract_all_messages_from_screenshot(self) -> List[str]:
        """从截图中提取所有消息文本（使用增强版OCR）"""
        try:
            # 使用增强版OCR提取所有消息
            print("🔍 使用增强版OCR分析截图...")
            
            # 提取所有匹配颜色的消息
            results = self.enhanced_ocr.extract_text_by_color(self.current_screenshot)
            
            if results:
                # 提取所有文本
                all_messages = [result['text'] for result in results]
                print(f"✅ OCR提取到 {len(all_messages)} 条消息")
                
                # 创建调试图片
                debug_path = self.current_screenshot.replace('.png', '_debug_all.png')
                self.enhanced_ocr.create_debug_image(self.current_screenshot, debug_path, results)
                
                return all_messages
            else:
                print("⚠️ 增强版OCR未能提取到消息")
                return []
                
        except Exception as e:
            print(f"❌ 增强版OCR提取失败: {e}")
            return []

    def extract_message_from_screenshot(self) -> Optional[str]:
        """从截图中提取消息文本（使用增强版OCR）"""
        try:
            # 使用增强版OCR提取最新消息
            print("使用增强版OCR分析截图...")
            
            # 提取最新3条消息
            latest_messages = self.enhanced_ocr.extract_latest_messages(
                self.current_screenshot, max_messages=3
            )
            
            if latest_messages:
                # 合并最新消息
                extracted_text = ' '.join(latest_messages)
                print(f"增强版OCR提取到最新消息: {extracted_text[:100]}...")
                
                # 创建调试图片
                debug_path = self.current_screenshot.replace('.png', '_debug.png')
                self.enhanced_ocr.create_debug_image(
                    self.current_screenshot, debug_path
                )
                
                return extracted_text
            else:
                print("增强版OCR未能提取到消息，尝试传统OCR...")
                # 备用：使用传统OCR
                extracted_text = extract_text_from_image(self.current_screenshot)
                if extracted_text:
                    print(f"传统OCR提取到文本: {extracted_text[:100]}...")
                    return extracted_text
                else:
                    print("所有OCR方法都未能提取到文本")
                    return None
                
        except Exception as e:
            print(f"增强版OCR提取失败: {e}")
            print("尝试传统OCR方法...")
            try:
                extracted_text = extract_text_from_image(self.current_screenshot)
                if extracted_text:
                    print(f"传统OCR提取到文本: {extracted_text[:100]}...")
                    return extracted_text
            except Exception as e2:
                print(f"传统OCR也失败: {e2}")
            return None

    def select_and_copy_new_message(self) -> Optional[str]:
        """选中并复制最新消息（备用方法）"""
        try:
            # 清空剪贴板，确保获取的是新内容
            pyperclip.copy("")
            time.sleep(0.2)
            
            # 计算最新消息的大概位置（聊天区域底部向上一些位置）
            # 从聊天区域底部向上移动100-150像素，通常是最新消息的位置
            click_x = self.chat_area[0] + 50  # 从左边开始一些，避免点击到边框
            click_y = self.chat_area[3] - 100  # 从底部向上100像素
            
            print(f"尝试点击位置: ({click_x}, {click_y})")
            
            # 先单击定位到消息区域
            pyautogui.click(click_x, click_y)
            time.sleep(0.3)
            
            # 尝试双击选中消息
            pyautogui.doubleClick(click_x, click_y)
            time.sleep(0.5)
            
            # 复制选中的文本
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.5)
            
            # 从剪贴板获取文本
            message_text = pyperclip.paste()
            
            if message_text.strip():
                print(f"复制到消息: {message_text[:100]}... (长度: {len(message_text.strip())})")
                return message_text.strip()
            else:
                print("剪贴板为空，尝试其他位置...")
                
                # 尝试另一个位置（更靠上一些）
                click_y_alt = self.chat_area[3] - 150
                print(f"尝试备用位置: ({click_x}, {click_y_alt})")
                
                pyautogui.click(click_x, click_y_alt)
                time.sleep(0.3)
                pyautogui.doubleClick(click_x, click_y_alt)
                time.sleep(0.5)
                pyautogui.hotkey('ctrl', 'c')
                time.sleep(0.5)
                
                message_text = pyperclip.paste()
                if message_text.strip():
                    print(f"备用位置复制到消息: {message_text[:100]}... (长度: {len(message_text.strip())})")
                    return message_text.strip()
                else:
                    print("所有位置都未能复制到消息")
                    return None
                
        except Exception as e:
            print(f"复制消息失败: {e}")
            return None

    def get_ai_reply(self, message: str) -> Optional[str]:
        """获取AI回复"""
        try:
            # 使用prompt管理模块生成提问内容
            prompt = get_prompt("wechat_assistant", text=message)
            
            print("正在获取AI回复...")
            response = self.chat_client.chat(prompt)
            
            if response:
                print(f"AI回复生成成功: {response[:100]}...")
                return response
            else:
                print("AI回复生成失败")
                return None
                
        except Exception as e:
            print(f"获取AI回复失败: {e}")
            return None

    def send_reply(self, reply_text: str):
        """发送回复"""
        try:
            # 点击输入框
            pyautogui.click(self.input_box)
            time.sleep(0.5)
            
            # 清空输入框（全选删除）
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            pyautogui.press('backspace')
            time.sleep(0.2)
            
            # 将回复文本复制到剪贴板并粘贴
            pyperclip.copy(reply_text)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            
            # 发送消息
            pyautogui.click(self.send_button)
            # 或者使用回车发送：pyautogui.press('enter')
            
            print(f"已发送回复: {reply_text[:50]}...")
            
        except Exception as e:
            print(f"发送回复失败: {e}")

    def monitor_wechat_chat(self, check_interval: int = 3):
        """主监控循环"""
        print("=== 开始监控微信聊天 ===")
        print("将鼠标移动到屏幕角落可紧急停止")
        print(f"检查间隔: {check_interval}秒")
        
        # 初始截图
        previous_screenshot = self.capture_chat_area()
        self.save_screenshot(previous_screenshot, self.previous_screenshot)
        
        message_count = 0
        
        while True:
            try:
                # 检测新消息
                has_new_msg, current_screenshot = self.detect_new_message(previous_screenshot)
                
                if has_new_msg:
                    print(f"\n检测到界面变化，分析消息...")
                    time.sleep(2)  # 等待消息完全加载
                    
                    # 提取所有检测到的消息
                    all_messages = self.extract_all_messages_from_screenshot()
                    
                    if all_messages:
                        print(f"📋 检测到 {len(all_messages)} 条消息:")
                        for i, msg in enumerate(all_messages):
                            print(f"  {i+1}. '{msg[:50]}...'")
                        
                        # 处理未处理的消息
                        new_messages_found = False
                        for message in all_messages:
                            if self.is_new_message(message):
                                new_messages_found = True
                                print(f"🆕 处理新消息: '{message[:50]}...'")
                                
                                # 获取AI回复
                                reply = self.get_ai_reply(message)
                                
                                if reply:
                                    # 发送回复
                                    self.send_reply(reply)
                                    
                                    # 标记为已处理
                                    self.add_processed_message(message)
                                    
                                    message_count += 1
                                    print(f"✅ 已处理消息数量: {message_count}")
                                else:
                                    print("❌ AI回复生成失败")
                        
                        if not new_messages_found:
                            print("⏭️ 没有新的未处理消息")
                    else:
                        print("❌ 未检测到有效消息")
                        
                        # 备用方法：尝试复制文本
                        print("尝试备用复制方法...")
                        backup_message = self.select_and_copy_new_message()
                        if backup_message and len(backup_message.strip()) >= 2:
                            if self.is_new_message(backup_message):
                                print(f"🆕 备用方法检测到新消息: '{backup_message[:50]}...'")
                                reply = self.get_ai_reply(backup_message)
                                if reply:
                                    self.send_reply(reply)
                                    self.add_processed_message(backup_message)
                                    message_count += 1
                                    print(f"✅ 已处理消息数量: {message_count}")
                            else:
                                print("⏭️ 备用方法检测到的消息已处理过")
                        else:
                            print("❌ 备用方法也未检测到有效消息")
                
                # 更新前一张截图
                previous_screenshot = current_screenshot
                self.save_screenshot(previous_screenshot, self.previous_screenshot)
                
                # 休眠一段时间再检查
                print(f".", end="", flush=True)
                time.sleep(check_interval)
                
            except pyautogui.FailSafeException:
                print("\n安全停止触发")
                break
            except KeyboardInterrupt:
                print("\n用户中断")
                break
            except Exception as e:
                print(f"\n监控循环出错: {e}")
                time.sleep(5)

    def test_coordinates(self):
        """测试坐标设置"""
        print("=== 坐标测试模式 ===")
        print(f"聊天区域: {self.chat_area}")
        print(f"输入框: {self.input_box}")
        print(f"发送按钮: {self.send_button}")
        
        # 测试截图
        print("\n测试截图功能...")
        screenshot = self.capture_chat_area()
        screenshot.save("test_screenshot.png")
        print("截图已保存为 test_screenshot.png")
        
        # 测试点击输入框
        print("\n测试输入框点击...")
        pyautogui.click(self.input_box)
        time.sleep(1)
        
        print("坐标测试完成")


def main():
    """主函数"""
    import sys
    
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
    
    # 开始监控
    try:
        assistant.monitor_wechat_chat(check_interval=check_interval)
    except KeyboardInterrupt:
        print("\n程序已退出")


if __name__ == "__main__":
    main()