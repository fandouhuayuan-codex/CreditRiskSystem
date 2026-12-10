# -*- coding: utf-8 -*-
"""特征工程对照实验服务：在与主训练完全一致的链路与参数下，
仅切换特征集合，比较 23 维原始特征与 33 维（含 10 个派生特征）的模型表现。

链路口径（与 TrainModelsView 主训练保持一致）：
  缺失值填充（数值取中位数、其余填 0）→ 派生特征构造 → StandardScaler 标准化
  → train_test_split(0.2, random_state=42, stratify=y) → SMOTE(0.5) 仅作用训练集
  → 五个模型（逻辑回归 / SVM / 随机森林 / LightGBM / XGBoost）按主训练默认参数训练
  → 同一套七项指标（准确率/精确率/召回率/F1/AUC/PR-AUC/KS）。

说明：派生特征在主训练中对全部五个模型统一生效（共享同一份特征矩阵），
因此本对照实验对五个模型分别在两种特征集合上训练，保证口径一致；
本实验仅切换特征集合，其余环节与参数不做改动。
"""
import os
import numpy as np
import pandas as pd
from django.conf import settings
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, average_precision_score,
)
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import lightgbm as lgb

from .ml_service import MLService
from .models import CreditCustomer

CSV_FILE = os.path.join(settings.BASE_DIR, 'upload_datasets', 'UCI_Credit_Card.csv')

# 与主训练 train_all 中 XGBoost 完全一致的调参
TUNED = {
    'n_estimators': 300,
    'max_depth': 4,
    'learning_rate': 0.05,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
}
SMOTE_RATIO = 0.5
TEST_SIZE = 0.2
RANDOM_STATE = 42

CONFIG_NOTE = (
    '对照口径：与主训练同一条链路、同一套参数——缺失值填充、派生特征构造、标准化、'
    '分层划分（test_size=0.2，random_state=42，stratify=y）、SMOTE 0.5 仅作用训练集；'
    '派生特征在主训练中对逻辑回归、SVM、随机森林、LightGBM、XGBoost 五个模型统一生效，'
    '本对照对五个模型分别在 23 维原始 / 33 维含派生特征上训练，指标口径与主训练七项指标一致。'
)

# 五个模型的标识与中文名（顺序与主训练结果表一致）
MODEL_LABELS = [
    {'key': 'LogisticRegression', 'zh': '逻辑回归'},
    {'key': 'SVM', 'zh': '支持向量机'},
    {'key': 'RandomForest', 'zh': '随机森林'},
    {'key': 'LightGBM', 'zh': 'LightGBM'},
    {'key': 'XGBoost', 'zh': 'XGBoost'},
]

# 七项评估指标的中文名与含义
METRIC_LABELS = [
    {'key': 'accuracy', 'zh': '准确率', 'desc': '预测正确的样本占全部样本的比例'},
    {'key': 'precision', 'zh': '精确率', 'desc': '预测为违约的客户中，真正违约的比例'},
    {'key': 'recall', 'zh': '召回率', 'desc': '真正违约的客户中，被模型识别出来的比例'},
    {'key': 'f1', 'zh': 'F1 分数', 'desc': '精确率与召回率的调和平均，综合衡量两者平衡'},
    {'key': 'auc', 'zh': 'ROC-AUC', 'desc': 'ROC 曲线下面积，衡量模型整体排序识别能力'},
    {'key': 'pr_auc', 'zh': 'PR-AUC（平均精确率）', 'desc': '精确率-召回率曲线下面积，类别不平衡时比 ROC-AUC 更敏感'},
    {'key': 'ks', 'zh': 'KS 值', 'desc': '好坏客户区分度，真正率与假正率的最大差值'},
]

# 10 个派生特征：英文、中文名、计算公式、参与的原始特征个数、业务含义
DERIVED_TABLE = [
    {'en': 'UTIL_CUR', 'zh': '当期额度利用率', 'formula': 'BILL_AMT1 / LIMIT_BAL', 'raw_count': 2, 'meaning': '当前账单金额占授信额度的比例，越高表示资金越紧张'},
    {'en': 'UTIL_MEAN', 'zh': '六期平均额度利用率', 'formula': 'mean(BILL_AMT1…BILL_AMT6) / LIMIT_BAL', 'raw_count': 7, 'meaning': '近六个月账单均值占额度比例，反映长期负债水平'},
    {'en': 'UTIL_MAX', 'zh': '六期峰值额度利用率', 'formula': 'max(BILL_AMT1…BILL_AMT6) / LIMIT_BAL', 'raw_count': 7, 'meaning': '近六个月账单峰值占额度比例，反映最紧张时期的负债压力'},
    {'en': 'PAY_RATIO', 'zh': '总体还款覆盖比', 'formula': 'ΣPAY_AMT1…PAY_AMT6 / ΣBILL_AMT1…BILL_AMT6', 'raw_count': 12, 'meaning': '累计还款金额占累计账单金额比例，衡量整体还款能力'},
    {'en': 'PAY_RATIO_1', 'zh': '近期还款覆盖比', 'formula': 'PAY_AMT1 / |BILL_AMT2|', 'raw_count': 2, 'meaning': '最近一期还款对上一期账单的覆盖情况，反映近期还款意愿'},
    {'en': 'STAT_MEAN', 'zh': '平均逾期状态', 'formula': 'mean(PAY_0, PAY_2, PAY_3, PAY_4, PAY_5, PAY_6)', 'raw_count': 6, 'meaning': '近六期还款状态的平均档位，反映逾期严重程度的平均水平'},
    {'en': 'STAT_MAX', 'zh': '最严重逾期档位', 'formula': 'max(PAY_0, PAY_2, PAY_3, PAY_4, PAY_5, PAY_6)', 'raw_count': 6, 'meaning': '近六期中出现过的最高逾期档位，反映最严重的逾期记录'},
    {'en': 'STAT_TREND', 'zh': '逾期走势差', 'formula': 'PAY_0 − PAY_6', 'raw_count': 2, 'meaning': '最近一期与最早一期还款状态之差，正值表示逾期加重，负值表示好转'},
    {'en': 'BILL_TREND', 'zh': '负债走势差', 'formula': 'BILL_AMT1 − BILL_AMT6', 'raw_count': 2, 'meaning': '最近一期与最早一期账单之差，反映负债是上升还是下降'},
    {'en': 'PAY_TOTAL', 'zh': '累计还款金额', 'formula': 'ΣPAY_AMT1…PAY_AMT6', 'raw_count': 6, 'meaning': '近六个月累计还款总额，反映还款投入规模'},
]

# 计算公式中涉及的原始字段说明（供页面图例展示）
RAW_FIELDS = [
    {'field': 'LIMIT_BAL', 'zh': '授信额度', 'desc': '客户信用卡总额度（人民币），衡量银行给予的信用上限'},
    {'field': 'BILL_AMT1 … BILL_AMT6', 'zh': '六期账单金额', 'desc': 'BILL_AMT1 为最近一期账单金额，BILL_AMT6 为最早一期账单金额，单位人民币'},
    {'field': 'PAY_AMT1 … PAY_AMT6', 'zh': '六期还款金额', 'desc': 'PAY_AMT1 为最近一期还款金额，PAY_AMT6 为最早一期还款金额，单位人民币'},
    {'field': 'PAY_0, PAY_2 … PAY_6', 'zh': '六期还款状态', 'desc': '各期逾期档位：-1 按时还款、0 使用循环额度、1 逾期 1 个月、2 逾期 2 个月……数值越大逾期越严重'},
]

# 对照实验流程（与主训练一致）
PIPELINE_STEPS = [
    '数据：UCI 信用卡违约数据集共 30000 条记录，含 ID 与违约标签；违约 6636 条（22.12%），正常 23364 条，无缺失值。',
    '划分：按 test_size=0.2、random_state=42、stratify=y 分层划分，训练集 24000 条、测试集 6000 条（正常 4673、违约 1327）。',
    '预处理：数值列用中位数填充、其余填 0；由原始字段计算 10 个派生特征；StandardScaler 标准化。',
    '采样：SMOTE 过采样 sampling_strategy=0.5，仅作用于训练集；训练集由 18691 正常 / 5309 违约变为 18691 正常 / 9345 违约。',
    '建模：逻辑回归、SVM、随机森林、LightGBM、XGBoost 五个模型按主训练默认参数训练；仅切换特征集合（23 维原始 / 33 维含派生）。',
    '评估：在同一测试集上计算七项指标，阈值 0.5 判定是否违约。',
]

# 各模型默认参数（与主训练 train_all 一致）
MODEL_PARAMS = [
    {'model': '逻辑回归', 'key': 'max_iter', 'zh': '最大迭代次数', 'value': '1000'},
    {'model': '支持向量机', 'key': 'kernel', 'zh': '核函数', 'value': 'rbf（径向基）'},
    {'model': '支持向量机', 'key': 'C', 'zh': '正则化系数', 'value': '1.0'},
    {'model': '支持向量机', 'key': 'gamma', 'zh': '核系数', 'value': 'scale'},
    {'model': '随机森林', 'key': 'n_estimators', 'zh': '决策树数量', 'value': '100'},
    {'model': 'LightGBM', 'key': 'random_state', 'zh': '随机种子', 'value': '42'},
    {'model': 'XGBoost', 'key': 'n_estimators', 'zh': '树的数量', 'value': '300'},
    {'model': 'XGBoost', 'key': 'max_depth', 'zh': '最大树深', 'value': '4'},
    {'model': 'XGBoost', 'key': 'learning_rate', 'zh': '学习率', 'value': '0.05'},
    {'model': 'XGBoost', 'key': 'subsample', 'zh': '样本采样比例', 'value': '0.8'},
    {'model': 'XGBoost', 'key': 'colsample_bytree', 'zh': '特征采样比例', 'value': '0.8'},
    {'model': 'XGBoost', 'key': 'scale_pos_weight', 'zh': '正样本类别权重', 'value': '2.0（采样后训练集负正比）'},
    {'model': 'XGBoost', 'key': 'random_state', 'zh': '随机种子', 'value': '42'},
]


def _load_frame():
    """优先读取数据库已存客户记录（与主训练数据源一致）；缺失时回退原始 CSV。"""
    rows = []
    for c in CreditCustomer.objects.all():
        row = dict(c.features_json or {})
        if 'default_payment' not in row and c.label is not None:
            row['default_payment'] = c.label
        rows.append(row)
    if rows:
        return pd.DataFrame(rows)
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        label_col = next((c for c in df.columns if 'default' in c.lower() and 'payment' in c.lower()), None)
        if label_col:
            df = df.rename(columns={label_col: 'default_payment'})
        return df
    raise ValueError('数据库与数据集目录中均无客户数据，请先上传数据集')


def _clean_and_derive(df):
    """复刻 MLService.preprocess 的填充与派生逻辑，返回清洗后的 DataFrame。"""
    d = df.copy()
    for col in d.columns:
        if col == 'default_payment' or col == 'customer_id' or col.upper() == 'ID':
            continue
        if 'default' in col.lower() or 'payment' in col.lower():
            continue
        if d[col].dtype.kind in 'biufc':
            d[col] = d[col].fillna(d[col].median())
        else:
            d[col] = d[col].fillna(0)
    d = MLService._add_derived_features(d)
    return d


def _feature_columns(df):
    derived = list(MLService._DERIVED)
    base_cols = [
        c for c in df.columns
        if c not in derived
        and c != 'default_payment' and c != 'customer_id' and c.upper() != 'ID'
        and 'default' not in c.lower() and 'payment' not in c.lower()
    ]
    fe_cols = base_cols + derived
    return base_cols, fe_cols


def _evaluate(y_true, y_pred, y_proba):
    """与 MLService._evaluate 一致的七项指标。"""
    fpr, tpr, _ = roc_curve(y_true, y_proba)
    ks = float(np.max(tpr - fpr))
    return {
        'accuracy': round(float(accuracy_score(y_true, y_pred)), 4),
        'precision': round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        'recall': round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        'f1': round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        'auc': round(float(roc_auc_score(y_true, y_proba)), 4),
        'pr_auc': round(float(average_precision_score(y_true, y_proba)), 4),
        'ks': round(ks, 4),
    }


def _score(model, X):
    """与主训练一致：有 predict_proba 取概率，否则 decision_function 经 sigmoid 映射。"""
    if hasattr(model, 'predict_proba'):
        return model.predict_proba(X)[:, 1]
    decision = model.decision_function(X)
    if decision.ndim > 1:
        decision = decision[:, 1]
    return 1.0 / (1.0 + np.exp(-decision))


def _build_models(spw):
    """按主训练 train_all 的默认参数构造五个模型。"""
    return {
        'LogisticRegression': LogisticRegression(max_iter=1000),
        'SVM': SVC(kernel='rbf', C=1.0, gamma='scale', probability=False, random_state=42),
        'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        'LightGBM': lgb.LGBMClassifier(random_state=42, verbose=-1),
        'XGBoost': xgb.XGBClassifier(
            eval_metric='logloss', random_state=RANDOM_STATE, use_label_encoder=False,
            scale_pos_weight=spw, **TUNED,
        ),
    }


def train_feature_mode(mode):
    """按指定特征集合训练五个模型，走与主训练一致的链路，返回各模型七项指标。

    mode:
      raw23 —— 23 维原始特征，不使用派生特征；
      fe33  —— 33 维原始 + 10 个派生特征。
    """
    if mode not in ('raw23', 'fe33'):
        raise ValueError('feature_mode 仅支持 raw23 / fe33')
    df = _clean_and_derive(_load_frame())
    base_cols, fe_cols = _feature_columns(df)
    cols = base_cols if mode == 'raw23' else fe_cols
    X = df[cols]
    y = df['default_payment'].astype(int)

    scaler = StandardScaler()
    X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)
    X_tr, X_te, y_tr, y_te = train_test_split(
        X_scaled, y, test_size=TEST_SIZE, random_state=RANDOM_STATE,
        shuffle=True, stratify=y,
    )
    sm = SMOTE(sampling_strategy=SMOTE_RATIO, random_state=RANDOM_STATE)
    X_tr_res, y_tr_res = sm.fit_resample(X_tr, y_tr)

    y_tr_a = np.asarray(y_tr_res)
    spw = round(int((y_tr_a == 0).sum()) / int((y_tr_a == 1).sum()), 2)

    metrics = {}
    for name, model in _build_models(spw).items():
        model.fit(X_tr_res, y_tr_a)
        y_pred = model.predict(X_te)
        y_proba = _score(model, X_te)
        met = _evaluate(np.asarray(y_te), y_pred, y_proba)
        met['spw'] = spw
        metrics[name] = met
    return {
        'feature_mode': mode,
        'n_features': len(cols),
        'metrics': metrics,
    }


def get_experiment_spec():
    """返回对照实验的流程、参数、指标中文名、模型清单与派生特征说明（静态口径，供页面展示）。"""
    return {
        'config_note': CONFIG_NOTE,
        'smote_ratio': SMOTE_RATIO,
        'pipeline_steps': PIPELINE_STEPS,
        'model_labels': MODEL_LABELS,
        'model_params': MODEL_PARAMS,
        'metric_labels': METRIC_LABELS,
        'derived_table': DERIVED_TABLE,
        'raw_fields': RAW_FIELDS,
    }
