# Image OCR Chat

一个基于OCR和AI的智能对话应用，能够截图识别文字并与DeepSeek AI进行对话。

## 功能特性

- 📸 屏幕截图功能
- 🔤 OCR文字识别
- 🤖 DeepSeek AI对话
- 📋 自动粘贴回复
- 🔍 截图内容对比

## 项目结构

```
image_ocr_chat/
├── src/                    # 源代码
│   └── image_ocr_chat/     # 主包
│       ├── __init__.py
│       ├── core/           # 核心功能
│       │   ├── __init__.py
│       │   ├── ocr.py      # OCR文字识别 & 图片对比
│       │   ├── chat.py     # AI对话
│       │   └── screenshot.py # 截图功能
│       └── utils/          # 工具函数
│           ├── __init__.py
│           └── paste.py    # 自动粘贴
├── scripts/               # 可执行脚本
│   ├── main.py           # 主程序入口
│   ├── screenshot.py     # 截图脚本
│   └── compare_screenshots.py # 截图对比脚本
├── tests/                # 测试文件
├── docs/                 # 文档
├── requirements.txt      # 依赖列表
└── README.md            # 项目说明
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用流程

1. **截图**：
```bash
python scripts/screenshot.py
```

2. **运行主程序**：
```bash
python scripts/main.py
# 或启用自动粘贴功能
python scripts/main.py --paste
```

### 新增功能：截图对比

3. **对比新旧截图**：
```bash
python scripts/compare_screenshots.py
```

## 功能说明

### 📸 截图功能
- 自动管理截图文件命名（screenshot_new.png, screenshot_old.png）
- 支持自定义截图区域
- 自动重命名现有截图

### 🔤 OCR文字识别
- 使用EasyOCR识别中英文文字
- 支持多种OCR方法
- 显示识别置信度

### 🤖 AI对话
- 集成DeepSeek API
- 支持连续对话
- 可配置API密钥

### 📋 自动粘贴
- 5秒倒计时提示
- 自动复制到剪贴板
- Ctrl+V粘贴并回车确认

### 🔍 截图对比
- **新增功能**：对比新旧截图文字相似度
- 智能判断内容变化程度
- 提供相似度评分和直观提示

## 配置

在 `src/image_ocr_chat/config/` 目录下配置API密钥等参数。