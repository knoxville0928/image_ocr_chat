# Image OCR Chat

一个基于图像OCR和AI对话的智能助手项目，支持从截图中提取文本并通过DeepSeek API进行智能对话。

## 功能特性

- 🖼️ **智能截图识别**：支持多种OCR引擎（EasyOCR、OpenCV）
- 🤖 **AI对话集成**：集成DeepSeek API，提供智能对话能力
- 💬 **微信助手**：专门的微信聊天助手，支持自动回复和消息处理
- 🔄 **消息去重**：智能识别重复消息，避免重复处理
- 📋 **自动粘贴**：支持将AI回复自动粘贴到目标应用
- 🎨 **增强OCR**：基于颜色的文本提取，提高识别准确率

## 项目结构

```
image_ocr_chat/
├── src/image_ocr_chat/           # 核心代码
│   ├── core/                     # 核心功能模块
│   │   ├── chat.py              # DeepSeek API对话客户端
│   │   ├── enhanced_ocr.py       # 增强版OCR功能
│   │   ├── ocr.py               # 基础OCR功能
│   │   ├── prompts.py           # 提示词管理
│   │   ├── screenshot.py        # 截图功能
│   │   └── wechat_assistant.py  # 微信自动助手
│   ├── utils/                    # 工具模块
│   │   └── paste.py             # 自动粘贴功能
│   └── config.py                 # 配置管理
├── scripts/                      # 脚本文件
│   ├── main.py                  # 主程序入口
│   ├── screenshot.py           # 截图脚本
│   ├── wechat_assistant.py      # 微信助手脚本
│   ├── prompt_manager.py        # 提示词管理脚本
│   └── compare_screenshots.py   # 截图对比脚本
├── requirements.txt              # 依赖包列表
├── .env                         # 环境变量配置
└── README.md                    # 项目说明文档
```

## 安装说明

### 环境要求

- Python 3.7+
- Windows/Linux/macOS

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd image_ocr_chat
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
创建 `.env` 文件并添加你的DeepSeek API密钥：
```
DEEPSEEK_API_KEY=your_api_key_here
```

## 使用方法

### 基础OCR识别

```bash
python scripts/main.py
```

### 启用自动粘贴功能

```bash
python scripts/main.py --paste
```

### 微信自动助手

```bash
python scripts/wechat_assistant.py
```

### 截图对比功能

```bash
python scripts/compare_screenshots.py
```

## 核心功能说明

### 1. OCR文本提取

支持多种OCR引擎：
- **EasyOCR**：高精度文字识别
- **OpenCV**：图像处理和文本检测
- **增强OCR**：基于颜色的智能文本提取

### 2. AI对话功能

- 集成DeepSeek API
- 支持自定义提示词
- 智能对话上下文管理
- 多种预设对话模式

### 3. 微信助手功能

- 自动检测新消息
- 智能消息去重
- 自动回复功能
- 聊天区域智能识别

### 4. 配置管理

- 支持环境变量配置
- `.env`文件配置
- 灵活的配置管理机制

## 依赖包说明

主要依赖包：
- `requests`：HTTP请求库
- `Pillow`：图像处理库
- `opencv-python`：计算机视觉库
- `easyocr`：OCR文字识别库
- `pyautogui`：自动化操作库
- `keyboard`：键盘控制库
- `pyperclip`：剪贴板操作库

## 配置说明

### 环境变量配置

在 `.env` 文件中配置以下变量：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
```

### 微信助手配置

在 `wechat_assistant.py` 中调整以下参数：

```python
self.chat_area = (500, 200, 1000, 800)  # 聊天区域坐标
self.input_box = (600, 850)             # 输入框坐标
self.send_button = (900, 850)           # 发送按钮坐标
```

## 使用示例

### 基础使用流程

1. 截取屏幕截图
2. 运行OCR识别提取文本
3. 通过DeepSeek API进行智能对话
4. 获取AI回复（可选自动粘贴）

### 微信助手使用流程

1. 启动微信助手
2. 自动监控微信聊天窗口
3. 检测新消息并进行OCR识别
4. 通过AI生成回复
5. 自动发送回复消息

## 注意事项

1. **API密钥安全**：请妥善保管你的DeepSeek API密钥
2. **屏幕坐标**：使用微信助手前需要根据屏幕分辨率调整坐标
3. **权限设置**：确保程序有足够的权限进行截图和自动化操作
4. **网络连接**：需要稳定的网络连接以访问DeepSeek API

## 故障排除

### 常见问题

1. **OCR识别失败**
   - 检查图片质量
   - 尝试不同的OCR引擎
   - 调整图像预处理参数

2. **API连接失败**
   - 检查API密钥是否正确
   - 确认网络连接正常
   - 检查API配额是否充足

3. **自动化操作失败**
   - 检查屏幕坐标设置
   - 确认目标应用窗口位置
   - 检查系统权限设置

## 开发说明

### 添加新的OCR引擎

1. 在 `core/ocr.py` 中添加新的OCR方法
2. 在 `core/enhanced_ocr.py` 中集成新引擎
3. 更新配置文件和提示词

### 扩展AI对话功能

1. 在 `core/chat.py` 中添加新的对话模式
2. 在 `core/prompts.py` 中添加新的提示词模板
3. 更新主程序逻辑

## 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交 GitHub Issue
- 发送邮件至项目维护者

---

**注意**：使用本项目时请遵守相关法律法规和平台使用条款。