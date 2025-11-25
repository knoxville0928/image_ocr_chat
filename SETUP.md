# 环境配置说明

## API密钥配置

为了安全地管理API密钥，本项目使用环境变量和配置文件的方式。

### 1. 创建配置文件

复制 `.env.example` 文件为 `.env`：

```bash
cp .env.example .env
```

### 2. 编辑配置文件

编辑 `.env` 文件，填入你的DeepSeek API密钥：

```env
# DeepSeek API配置
DEEPSEEK_API_KEY=your_actual_api_key_here
```

### 3. 配置优先级

系统会按以下优先级获取API密钥：

1. **环境变量** - 最高优先级
2. **`.env` 文件** - 中等优先级  
3. **代码中的默认值** - 最低优先级（已移除）

### 4. 安全说明

- `.env` 文件已添加到 `.gitignore`，不会被提交到版本控制
- 请勿将包含真实API密钥的 `.env` 文件分享给他人
- 建议定期更换API密钥
- 在生产环境中建议使用环境变量而非配置文件

### 5. 使用方法

#### 方法一：环境变量（推荐）
```bash
export DEEPSEEK_API_KEY=your_api_key_here
python scripts/main.py
```

#### 方法二：配置文件
```bash
# 确保 .env 文件包含正确的API密钥
python scripts/main.py
```

#### 方法三：代码中指定（不推荐）
```python
from image_ocr_chat.core.chat import DeepSeekChat
chat = DeepSeekChat(api_key="your_api_key_here")
```

## 其他配置

项目支持通过 `.env` 文件配置其他参数，格式如下：

```env
DEEPSEEK_API_KEY=your_api_key_here
# 未来可以添加其他配置项
# CHECK_INTERVAL=3
# CHAT_AREA_LEFT=500
# CHAT_AREA_TOP=200
```

## 故障排除

### API密钥未找到错误
如果遇到 "API key is required" 错误，请检查：

1. `.env` 文件是否存在
2. `.env` 文件中是否正确设置了 `DEEPSEEK_API_KEY`
3. 环境变量是否正确设置

### 权限问题
确保 `.env` 文件权限正确：
```bash
chmod 600 .env
```