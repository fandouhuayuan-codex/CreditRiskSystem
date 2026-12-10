import os
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve, average_precision_score, precision_recall_curve
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import lightgbm as lgb
import joblib
from django.conf import settings

MODEL_DIR = settings.MODEL_DIR


class MLService:
    # 派生特征：由原始字段直接计算，不增加前端输入项
    _BILL = ['BILL_AMT1', 'BILL_AMT2', 'BILL_AMT3', 'BILL_AMT4', 'BILL_AMT5', 'BILL_AMT6']
    _PAY = ['PAY_AMT1', 'PAY_AMT2', 'PAY_AMT3', 'PAY_AMT4', 'PAY_AMT5', 'PAY_AMT6']
    _STAT = ['PAY_0', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6']
    _DERIVED = ['UTIL_CUR', 'UTIL_MEAN', 'UTIL_MAX', 'PAY_RATIO', 'PAY_RATIO_1',
                'STAT_MEAN', 'STAT_MAX', 'STAT_TREND', 'BILL_TREND', 'PAY_TOTAL']
    _EPS = 1e-6

    def __init__(self, df: pd.DataFrame, label_col='default_payment'):
        self.df = df.copy()
        self.label_col = label_col
        if self.label_col not in df.columns:
            candidates = [c for c in df.columns if 'default' in c.lower() or 'payment' in c.lower()]
            if candidates:
                self.label_col = candidates[0]
        self.feature_cols = [
            c for c in df.columns
            if c != self.label_col
            and c != 'customer_id'
            and c.upper() != 'ID'
            and 'default' not in c.lower()
            and 'payment' not in c.lower()
        ]
        self.scaler = StandardScaler()
        self.models = {}
        self.metrics = {}

    def preprocess(self):
        df = self.df.copy()
        for col in df.columns:
            if col == self.label_col or col == 'customer_id' or col.upper() == 'ID':
                continue
            if 'default' in col.lower() or 'payment' in col.lower():
                continue
            if df[col].dtype.kind in 'biufc':
                median = df[col].median()
                df[col] = df[col].fillna(median)
            else:
                df[col] = df[col].fillna(0)
        df = self._add_derived_features(df)
        # 派生后重算特征列，使标准化与训练都包含派生特征
        self.feature_cols = [
            c for c in df.columns
            if c != self.label_col
            and c != 'customer_id'
            and c.upper() != 'ID'
            and 'default' not in c.lower()
            and 'payment' not in c.lower()
        ]
        self.df_clean = df
        X = df[self.feature_cols]
        y = df[self.label_col].astype(int)
        X_scaled = pd.DataFrame(self.scaler.fit_transform(X), columns=self.feature_cols)
        self.X = X_scaled
        self.y = y
        return self.X, self.y

    @classmethod
    def _add_derived_features(cls, df):
        """由原始字段派生比例型与趋势型特征；字段不全时原样返回，保证兼容性。"""
        d = df.copy()
        need = ['LIMIT_BAL'] + cls._BILL + cls._PAY + cls._STAT
        if not all(c in d.columns for c in need):
            return d
        try:
            eps = cls._EPS
            for c in cls._BILL + cls._PAY + cls._STAT:
                d[c] = pd.to_numeric(d[c], errors='coerce').fillna(0)
            d['LIMIT_BAL'] = pd.to_numeric(d['LIMIT_BAL'], errors='coerce').fillna(0)
            d['UTIL_CUR'] = d['BILL_AMT1'] / (d['LIMIT_BAL'] + eps)
            d['UTIL_MEAN'] = d[cls._BILL].mean(axis=1) / (d['LIMIT_BAL'] + eps)
            d['UTIL_MAX'] = d[cls._BILL].max(axis=1) / (d['LIMIT_BAL'] + eps)
            d['PAY_RATIO'] = d[cls._PAY].sum(axis=1) / (d[cls._BILL].sum(axis=1) + eps)
            d['PAY_RATIO_1'] = d['PAY_AMT1'] / (d['BILL_AMT2'].abs() + eps)
            d['STAT_MEAN'] = d[cls._STAT].mean(axis=1)
            d['STAT_MAX'] = d[cls._STAT].max(axis=1)
            d['STAT_TREND'] = d['PAY_0'] - d['PAY_6']
            d['BILL_TREND'] = d['BILL_AMT1'] - d['BILL_AMT6']
            d['PAY_TOTAL'] = d[cls._PAY].sum(axis=1)
            for c in cls._DERIVED:
                d[c] = pd.to_numeric(d[c], errors='coerce')
            d[cls._DERIVED] = d[cls._DERIVED].replace([np.inf, -np.inf], np.nan).fillna(0)
        except Exception:
            return df
        return d

    @staticmethod
    def _pos_weight(y):
        """按训练集负正样本之比给出类别权重，用于代价敏感学习。"""
        y = np.asarray(y)
        pos = int((y == 1).sum())
        neg = int((y == 0).sum())
        return round(neg / pos, 2) if pos > 0 else 1.0

    def train_test_split(self, test_size=0.2, random_state=42, shuffle=True):
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=test_size, random_state=random_state, shuffle=shuffle,
            stratify=self.y if shuffle else None
        )
        self.X_train, self.X_test, self.y_train, self.y_test = X_train, X_test, y_train, y_test
        return X_train, X_test, y_train, y_test

    def apply_smote(self, sampling_strategy=0.5, random_state=42):
        sm = SMOTE(sampling_strategy=sampling_strategy, random_state=random_state)
        X_res, y_res = sm.fit_resample(self.X_train, self.y_train)
        self.X_train_res, self.y_train_res = X_res, y_res
        return X_res, y_res

    def _evaluate(self, model, X, y_true):
        y_pred = model.predict(X)
        if hasattr(model, "predict_proba"):
            y_proba = model.predict_proba(X)[:, 1]
        else:
            try:
                y_proba = model.decision_function(X)
                if len(y_proba.shape) > 1:
                    y_proba = y_proba[:, 1]
                # 使用 sigmoid (Platt scaling) 将 decision_function 映射到 [0,1]
                y_proba = 1.0 / (1.0 + np.exp(-y_proba))
            except:
                y_proba = np.zeros_like(y_pred, dtype=float)
        # 计算 KS 值
        fpr, tpr, _ = roc_curve(y_true, y_proba)
        ks = float(np.max(tpr - fpr))
        # PR-AUC（平均精确率，在类别不平衡数据上比 ROC-AUC 更敏感）
        pr_auc = float(average_precision_score(y_true, y_proba))
        metrics = {
            'accuracy': float(accuracy_score(y_true, y_pred)),
            'precision': float(precision_score(y_true, y_pred, zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, zero_division=0)),
            'f1': float(f1_score(y_true, y_pred, zero_division=0)),
            'auc': float(roc_auc_score(y_true, y_proba)),
            'pr_auc': pr_auc,
            'ks': ks
        }
        return metrics, y_proba

    def get_roc_data(self, model, X, y_true):
        """获取 ROC 曲线数据，用于前端可视化"""
        if hasattr(model, "predict_proba"):
            y_proba = model.predict_proba(X)[:, 1]
        else:
            try:
                y_proba = model.decision_function(X)
                if len(y_proba.shape) > 1:
                    y_proba = y_proba[:, 1]
                # 使用 sigmoid (Platt scaling)
                y_proba = 1.0 / (1.0 + np.exp(-y_proba))
            except:
                return {'fpr': [], 'tpr': []}
        fpr, tpr, thresholds = roc_curve(y_true, y_proba)
        # 降采样到最多 200 个点，避免数据过大
        step = max(1, len(fpr) // 200)
        return {
            'fpr': [float(x) for x in fpr[::step]],
            'tpr': [float(x) for x in tpr[::step]],
            'auc': float(roc_auc_score(y_true, y_proba))
        }

    def get_confusion_matrix(self, model, X, y_true):
        """基于给定测试集计算混淆矩阵，保证与指标同口径"""
        y_pred = model.predict(X)
        y_true = np.asarray(y_true)
        tn = int(((y_pred == 0) & (y_true == 0)).sum())
        fp = int(((y_pred == 1) & (y_true == 0)).sum())
        fn = int(((y_pred == 0) & (y_true == 1)).sum())
        tp = int(((y_pred == 1) & (y_true == 1)).sum())
        return {'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp}

    def grid_search_cv(self, estimator, param_grid, X, y, cv=3, scoring='roc_auc', n_jobs=-1):
        grid = GridSearchCV(estimator=estimator, param_grid=param_grid, cv=cv, scoring=scoring, n_jobs=n_jobs)
        grid.fit(X, y)
        return grid.best_estimator_, grid.best_params_, grid.best_score_

    def train_all(self, use_gridsearch=False):
        X_tr = self.X_train_res if hasattr(self, 'X_train_res') else self.X_train
        y_tr = self.y_train_res if hasattr(self, 'y_train_res') else self.y_train
        X_val = self.X_test
        y_val = self.y_test

        # Logistic Regression
        lr = LogisticRegression(max_iter=1000)
        if use_gridsearch:
            param_grid = {'C': [0.01, 0.1, 1, 10]}
            best_lr, _, _ = self.grid_search_cv(lr, param_grid, X_tr, y_tr)
            lr = best_lr
        else:
            lr.fit(X_tr, y_tr)
        self.models['LogisticRegression'] = lr
        self.metrics['LogisticRegression'], _ = self._evaluate(lr, X_val, y_val)

        # SVM (probability=False 加快训练，预测时用 decision_function)
        svm = SVC(kernel='rbf', C=1.0, gamma='scale', probability=False, random_state=42)
        if use_gridsearch:
            param_grid = {'C': [0.1, 1], 'gamma': ['scale'], 'kernel': ['rbf']}
            best_svm, _, _ = self.grid_search_cv(svm, param_grid, X_tr, y_tr)
            svm = best_svm
        else:
            svm.fit(X_tr, y_tr)
        self.models['SVM'] = svm
        self.metrics['SVM'], _ = self._evaluate(svm, X_val, y_val)

        # RandomForest
        rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        if use_gridsearch:
            param_grid = {'n_estimators': [50, 100], 'max_depth': [5, 10, None]}
            best_rf, _, _ = self.grid_search_cv(rf, param_grid, X_tr, y_tr)
            rf = best_rf
        else:
            rf.fit(X_tr, y_tr)
        self.models['RandomForest'] = rf
        self.metrics['RandomForest'], _ = self._evaluate(rf, X_val, y_val)

        # LightGBM
        lgbm = lgb.LGBMClassifier(random_state=42, verbose=-1)
        if use_gridsearch:
            param_grid = {'num_leaves': [31, 63], 'n_estimators': [100, 200], 'learning_rate': [0.05, 0.1]}
            best_lgbm, _, _ = self.grid_search_cv(lgbm, param_grid, X_tr, y_tr)
            lgbm = best_lgbm
        else:
            lgbm.fit(X_tr, y_tr)
        self.models['LightGBM'] = lgbm
        self.metrics['LightGBM'], _ = self._evaluate(lgbm, X_val, y_val)

        # XGBoost（针对类别不平衡：引入类别权重并按验证结果调整树参数）
        spw = self._pos_weight(y_tr)
        xgb_clf = xgb.XGBClassifier(
            eval_metric='logloss', random_state=42, use_label_encoder=False,
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, scale_pos_weight=spw
        )
        if use_gridsearch:
            param_grid = {'max_depth': [3, 6], 'n_estimators': [100, 200], 'learning_rate': [0.05, 0.1]}
            best_xgb, _, _ = self.grid_search_cv(xgb_clf, param_grid, X_tr, y_tr)
            xgb_clf = best_xgb
        else:
            xgb_clf.fit(X_tr, y_tr)
        self.models['XGBoost'] = xgb_clf
        self.metrics['XGBoost'], _ = self._evaluate(xgb_clf, X_val, y_val)

        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        for name, model in self.models.items():
            path = os.path.join(MODEL_DIR, f'{name}_{timestamp}.joblib')
            joblib.dump(model, path)
        # 同步保存推理所需的标准化器与特征列清单，保证预测阶段复用训练参数、不重新拟合
        joblib.dump(self.scaler, os.path.join(MODEL_DIR, 'scaler_latest.joblib'))
        with open(os.path.join(MODEL_DIR, 'feature_cols_latest.json'), 'w', encoding='utf-8') as f:
            json.dump(list(self.feature_cols), f, ensure_ascii=False)
        return self.metrics

    @classmethod
    def for_inference(cls):
        """加载训练阶段保存的标准化器与特征列清单。

        预测、批量预测与SHAP解释统一走此入口，避免在推理时重新拟合标准化器，
        从而保证训练与推理的特征尺度一致。
        """
        scaler_path = os.path.join(MODEL_DIR, 'scaler_latest.joblib')
        cols_path = os.path.join(MODEL_DIR, 'feature_cols_latest.json')
        if not (os.path.exists(scaler_path) and os.path.exists(cols_path)):
            return None
        obj = cls.__new__(cls)
        obj.scaler = joblib.load(scaler_path)
        with open(cols_path, 'r', encoding='utf-8') as f:
            obj.feature_cols = json.load(f)
        obj.models = {}
        return obj

    def get_feature_importance(self, topn=10):
        if 'XGBoost' in self.models:
            model = self.models['XGBoost']
            try:
                importances = model.feature_importances_
                feat_imp = {k: float(v) for k, v in zip(self.feature_cols, importances)}
                sorted_imp = dict(sorted(feat_imp.items(), key=lambda item: item[1], reverse=True)[:topn])
                return sorted_imp
            except:
                pass
        if 'RandomForest' in self.models:
            model = self.models['RandomForest']
            importances = model.feature_importances_
            feat_imp = {k: float(v) for k, v in zip(self.feature_cols, importances)}
            sorted_imp = dict(sorted(feat_imp.items(), key=lambda item: item[1], reverse=True)[:topn])
            return sorted_imp
        return {}

    def predict_single(self, x_dict, model_name='XGBoost', threshold=0.5):
        X = pd.DataFrame([x_dict])
        X = self._add_derived_features(X)
        for col in self.feature_cols:
            if col not in X.columns:
                X[col] = 0
        X = X[self.feature_cols]
        X_scaled = pd.DataFrame(self.scaler.transform(X), columns=self.feature_cols)

        model = self.models.get(model_name)
        if model is None:
            model_files = [f for f in os.listdir(MODEL_DIR) if f.startswith(model_name)]
            if not model_files:
                raise ValueError("No model available")
            latest = sorted(model_files)[-1]
            model = joblib.load(os.path.join(MODEL_DIR, latest))
            self.models[model_name] = model

        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(X_scaled)[:, 1][0]
        else:
            decision = model.decision_function(X_scaled)
            if len(decision.shape) > 1:
                decision = decision[:, 1]
            decision_val = decision[0] if hasattr(decision, '__len__') else decision
            # 使用 sigmoid (Platt scaling) 将 decision_function 映射到 [0,1]
            # 注意：不能用 min-max 归一化，因为单样本时 min=max，结果恒为 0
            proba = 1.0 / (1.0 + np.exp(-float(decision_val)))
        label = int(proba >= threshold)
        return label, float(proba)
