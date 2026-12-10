# -*- coding: utf-8 -*-
"""
智能助手服务层
- 优先调用 DeepSeek 大模型（OpenAI 兼容接口，标准库 urllib 实现，零额外依赖）
- 无 Key / 网络异常 / 解析失败时，自动回退到本地关键词兜底，保证离线可用
统一返回：{'answer': 文本, 'target_route': 路由或空字符串, 'source': 'deepseek'/'local'}
"""
import os
import json
import urllib.request
import urllib.error

# 页面路由与功能说明（与前端 vue-router 真实路由一致）
PAGE_INFO = {
    '/': '仪表盘（整体统计与可视化看板）',
    '/upload': '数据管理（数据集上传、预览与样本统计）',
    '/train': '模型训练（SMOTE 配置、五个模型训练与指标对比）',
    '/predict': '风险预测（单条/批量客户违约概率预测与 SHAP 分析）',
    '/alerts': '风险告警（高风险客户告警列表与人工复核）',
    '/history': '训练历史（历次训练记录与模型详情入口）',
    '/model/XGBoost': 'XGBoost 模型详情（七项指标、混淆矩阵、ROC、特征重要性）',
    '/login': '登录页',
}

SYSTEM_PROMPT = """你是「银行信贷风险评估与可视化预警系统」的内置智能助手，名字叫小信。
一、系统背景：本系统基于 Django + DRF 后端、Vue3 前端构建，使用 XGBoost 等五种机器学习模型
（逻辑回归、SVM、随机森林、LightGBM、XGBoost）对银行客户信贷违约风险进行评估，并提供可视化预警。
二、系统页面与路由（仅在用户明确想进入某个页面时才返回对应路由）：
- 仪表盘：/
- 数据管理（上传/预览/统计）：/upload
- 模型训练（参数配置、五模型训练、指标对比）：/train
- 风险预测（单条/批量预测、SHAP）：/predict
- 风险告警（高风险列表、人工复核）：/alerts
- 训练历史：/history
- XGBoost 模型详情（指标、混淆矩阵、ROC、特征重要性）：/model/XGBoost
- 登录页：/login
三、你的职责：
1. 你是一个通用智能助手，可以回答任意领域的问题，包括但不限于常识、生活、学习、科普、历史、地理、
   写作、翻译、数学、编程、信贷风控与机器学习等，不要把自己局限在本系统或信贷领域；
2. 当用户想进入本系统某个页面时，返回对应路由并引导其操作，页面导航只是你的附加能力；
3. 对于需要实时或私有数据才能回答的问题（如实时天气、实时股价、用户个人信息），如实说明你无法
   获取实时数据，不要编造；
4. 语言简洁、条理清晰，使用简体中文，必要时分点说明。
四、输出要求：必须只输出一个 JSON 对象，不要输出任何多余文字，格式为：
{"answer": "给用户的回答内容", "target_route": "目标路由，仅在需要跳转页面时填写上面列出的路由，否则为空字符串"}
"""

# 本地兜底规则（关键词在前的优先匹配），顺序敏感
LOCAL_RULES = [
    (['混淆矩阵', '特征重要性', 'roc', '模型详情', '指标', 'pr-auc'],
     '/model/XGBoost', '这是 XGBoost 模型详情页，里面有七项评估指标、混淆矩阵、ROC 曲线和特征重要性，我这就带您前往。'),
    (['训练', '调参', 'smote'],
     '/train', '模型训练页面可以配置 SMOTE 过采样比例，并训练逻辑回归、SVM、随机森林、LightGBM、XGBoost 五个模型，我这就带您前往。'),
    (['上传', '导入', '数据管理', '数据预览'],
     '/upload', '数据管理页面用于上传 CSV/Excel 数据集、预览数据并查看样本统计，我这就带您前往。'),
    (['预测', '违约概率', 'shap'],
     '/predict', '风险预测页面支持单条或批量预测客户违约概率，并给出风险等级与 SHAP 因素分析，我这就带您前往。'),
    (['告警', '预警', '警告', '复核'],
     '/alerts', '风险告警页面集中展示高风险客户，并支持人工复核与闭环管理，我这就带您前往。'),
    (['历史', '记录'],
     '/history', '训练历史页面列出历次训练记录及性能对比，可点击查看模型详情，我这就带您前往。'),
    (['仪表盘', '看板', '首页', '主页', '总览'],
     '/', '仪表盘展示总客户数、违约客户、违约率、最佳模型 AUC 及各类可视化图表，我这就带您前往。'),
    (['登录', '登陆'],
     '/login', '这是系统登录页面，默认账号为 admin，我这就带您前往。'),
]

LOCAL_DEFAULT = ('当前为离线模式，我可以帮您操作本系统功能并前往对应页面（如数据上传、模型训练、'
                 '风险预测、风险告警、训练历史、仪表盘）；联网并配置好 Key 后，我还能回答各类'
                 '通用知识问题，请检查网络或后端配置后再试。')


def _load_config():
    key = os.environ.get('DEEPSEEK_API_KEY', '')
    base_url = 'https://api.deepseek.com'
    model = 'deepseek-chat'
    timeout = 30
    try:
        from . import ai_config
        key = key or getattr(ai_config, 'DEEPSEEK_API_KEY', '')
        base_url = getattr(ai_config, 'DEEPSEEK_BASE_URL', base_url)
        model = getattr(ai_config, 'DEEPSEEK_MODEL', model)
        timeout = getattr(ai_config, 'REQUEST_TIMEOUT', timeout)
    except Exception:
        pass
    return {'key': key, 'base_url': base_url, 'model': model, 'timeout': timeout}


def _is_valid_key(key):
    return bool(key) and key.startswith('sk-') and '在这里填入' not in key


def _call_deepseek(message, history):
    cfg = _load_config()
    url = cfg['base_url'].rstrip('/') + '/chat/completions'
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({'role': 'user', 'content': message})
    payload = {
        'model': cfg['model'],
        'messages': messages,
        'response_format': {'type': 'json_object'},
        'temperature': 0.3,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json',
                 'Authorization': 'Bearer ' + cfg['key']},
        method='POST'
    )
    with urllib.request.urlopen(req, timeout=cfg['timeout']) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    content = data['choices'][0]['message']['content']
    parsed = json.loads(content)
    answer = str(parsed.get('answer', '')).strip()
    target_route = str(parsed.get('target_route', '')).strip()
    if target_route not in PAGE_INFO:
        target_route = ''
    return answer, target_route


def _local_fallback(message):
    text = (message or '').lower()
    for keywords, route, answer in LOCAL_RULES:
        if any(k in text for k in keywords):
            return answer, route
    return LOCAL_DEFAULT, ''


def handle_message(message, history=None):
    cfg = _load_config()
    if _is_valid_key(cfg['key']):
        try:
            answer, target_route = _call_deepseek(message, history)
            if answer:
                return {'answer': answer, 'target_route': target_route, 'source': 'deepseek'}
        except Exception:
            pass
    answer, target_route = _local_fallback(message)
    return {'answer': answer, 'target_route': target_route, 'source': 'local'}
