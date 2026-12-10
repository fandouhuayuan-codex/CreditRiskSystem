# -*- coding: utf-8 -*-
"""
DeepSeek 智能助手配置模板（此文件可提交到 GitHub，不含真实密钥）
使用方法：复制本文件为 ai_config.py，把下面的占位符替换为你的真实 API Key
"""

# 在 https://platform.deepseek.com 控制台创建的 API Key，形如 sk-xxxxxxxx
DEEPSEEK_API_KEY = 'sk-在这里填入你的真实Key'

# DeepSeek 接口地址（OpenAI 兼容），一般无需修改
DEEPSEEK_BASE_URL = 'https://api.deepseek.com'

# 调用的模型名称
DEEPSEEK_MODEL = 'deepseek-chat'

# 请求超时时间（秒）
REQUEST_TIMEOUT = 30
