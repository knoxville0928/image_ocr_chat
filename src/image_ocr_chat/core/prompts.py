#!/usr/bin/env python3
"""Prompt管理模块"""

from typing import Dict, Any

# 基础prompt模板
PROMPT_TEMPLATES = {
    "summary": "请分析以下从图片中提取的文本内容：\n\n{text}\n\n请用简洁的语言总结这段文本的主要内容，不要使用markdown格式，直接给出结果。",
    "wechat_summary": "请分析以下文本内容：\n\n{text}\n\n请用简洁的语言总结主要内容，适合微信聊天使用。要求：1. 不要使用markdown格式 2. 不要分析过程 3. 直接给出结果 4. 语言自然流畅",
    "wechat_assistant": "你是一个微信聊天助手，请根据以下聊天内容生成合适的回复：\n\n{text}\n\n要求：1. 回复要自然、友好、简洁 2. 适合微信聊天场景 3. 不要使用markdown格式 4. 直接给出回复内容 5. 如果是问题请直接回答，如果是陈述请适当回应",
    "analysis": "请仔细分析以下文本内容：\n\n{text}\n\n请提供详细的分析和见解。",
    "qa": "基于以下文本内容：\n\n{text}\n\n请回答以下问题：{question}",
    "translation": "请将以下文本翻译成{target_language}：\n\n{text}",
    "rewrite": "请重新组织和改写以下文本，使其更加清晰和有条理：\n\n{text}"
}


def get_prompt(template_name: str, **kwargs) -> str:
    """
    获取格式化后的prompt
    
    Args:
        template_name: prompt模板名称
        **kwargs: 模板参数
        
    Returns:
        格式化后的prompt字符串
    """
    if template_name not in PROMPT_TEMPLATES:
        raise ValueError(f"未知的prompt模板: {template_name}")
    
    template = PROMPT_TEMPLATES[template_name]
    
    try:
        return template.format(**kwargs)
    except KeyError as e:
        raise ValueError(f"缺少必要的参数: {e}")


def list_prompts() -> Dict[str, str]:
    """
    列出所有可用的prompt模板
    
    Returns:
        包含所有prompt模板的字典
    """
    return PROMPT_TEMPLATES.copy()


def add_prompt(template_name: str, template: str):
    """
    添加新的prompt模板
    
    Args:
        template_name: 模板名称
        template: 模板内容
    """
    PROMPT_TEMPLATES[template_name] = template


def remove_prompt(template_name: str):
    """
    删除prompt模板
    
    Args:
        template_name: 要删除的模板名称
    """
    if template_name in PROMPT_TEMPLATES:
        del PROMPT_TEMPLATES[template_name]


# 预定义的prompt组合
PRESET_PROMPTS = {
    "quick_analysis": {
        "template": "summary",
        "params": {}
    },
    "detailed_analysis": {
        "template": "analysis", 
        "params": {}
    },
    "english_translation": {
        "template": "translation",
        "params": {"target_language": "英语"}
    }
}


def get_preset_prompt(preset_name: str, text: str, **additional_params) -> str:
    """
    获取预设的prompt组合
    
    Args:
        preset_name: 预设名称
        text: 要处理的文本
        additional_params: 额外的参数
        
    Returns:
        格式化后的prompt
    """
    if preset_name not in PRESET_PROMPTS:
        raise ValueError(f"未知的预设prompt: {preset_name}")
    
    preset = PRESET_PROMPTS[preset_name]
    params = {"text": text, **preset["params"], **additional_params}
    
    return get_prompt(preset["template"], **params)