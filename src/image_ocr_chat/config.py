"""配置管理模块"""

import os
from typing import Optional
from pathlib import Path


class Config:
    """配置管理类"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.env_file = self.project_root / ".env"
    
    def get_deepseek_api_key(self) -> Optional[str]:
        """获取DeepSeek API密钥"""
        # 优先从环境变量获取
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if api_key:
            return api_key
        
        # 从.env文件获取
        if self.env_file.exists():
            try:
                with open(self.env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith('DEEPSEEK_API_KEY='):
                            return line.split('=', 1)[1].strip()
            except Exception as e:
                print(f"读取.env文件失败: {e}")
        
        return None
    
    def get_config_value(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """获取配置值"""
        # 优先从环境变量获取
        value = os.getenv(key)
        if value:
            return value
        
        # 从.env文件获取
        if self.env_file.exists():
            try:
                with open(self.env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith(f'{key}='):
                            return line.split('=', 1)[1].strip()
            except Exception as e:
                print(f"读取.env文件失败: {e}")
        
        return default


# 全局配置实例
config = Config()