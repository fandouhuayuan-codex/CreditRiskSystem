# -*- coding: utf-8 -*-
"""
基于 CreditRiskSystem 真实代码生成软件工程设计图（PNG）
输出目录与本脚本相同
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch, Rectangle, Polygon

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

OUT = os.path.dirname(os.path.abspath(__file__))

# 配色（专业蓝灰绿，避免花哨）
C_HEAD = '#1f6fb2'
C_BLUE = '#dbe9f6'
C_BLUE_E = '#2b6fb0'
C_GREEN = '#d9efe0'
C_GREEN_E = '#2e8b57'
C_ORANGE = '#fdeedd'
C_ORANGE_E = '#e08a3c'
C_GRAY = '#eef1f5'
C_GRAY_E = '#6b7785'
C_PURPLE = '#e7eef8'
C_RED = '#f8d9d9'
C_RED_E = '#c0392b'


def new_ax(w=14, h=10):
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    return fig, ax


def box(ax, x, y, w, h, text, fc=C_BLUE, ec=C_BLUE_E, fs=11, tc='#10243b', bold=False, rounded=0.02):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0.2,rounding_size={rounded*100}",
                       fc=fc, ec=ec, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
            fontsize=fs, color=tc, weight='bold' if bold else 'normal', linespacing=1.4)


def rect(ax, x, y, w, h, text, fc=C_GRAY, ec=C_GRAY_E, fs=11, tc='#10243b', bold=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
            fontsize=fs, color=tc, weight='bold' if bold else 'normal', linespacing=1.4)


def arrow(ax, p1, p2, text='', color='#33475b', fs=9, ls='-', rad=0.0):
    a = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=14,
                        color=color, lw=1.3, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)
    if text:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my, text, ha='center', va='center', fontsize=fs,
                color=color, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.2))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('已生成:', name)


# ============ 图1 系统架构图 ============
def diagram_architecture():
    fig, ax = new_ax(14, 10)
    ax.text(50, 97, '图  系统总体架构图（前后端分离 B/S 架构）', ha='center', fontsize=15, weight='bold')

    # 表示层（前端）
    rect(ax, 6, 78, 88, 12, '', fc='#f4f8fc', ec=C_BLUE_E)
    ax.text(9, 87.5, '表示层\n（浏览器）', ha='center', va='center', fontsize=11, weight='bold', color=C_BLUE_E)
    fe = ['登录页', '数据管理', '模型训练', '风险预测', '风险告警', '训练历史', '可视化看板']
    for i, t in enumerate(fe):
        box(ax, 20 + i * 10.4, 81.5, 9.6, 6, t, fc=C_BLUE, ec=C_BLUE_E, fs=9.5)
    ax.text(50, 78.6, 'Vue3 + Vite + Element Plus + ECharts（Axios 发起 HTTP 请求）', ha='center', fontsize=9, color='#445566')

    # 逻辑层（后端）
    rect(ax, 6, 48, 88, 24, '', fc='#f7fbf8', ec=C_GREEN_E)
    ax.text(9, 60, '应用逻辑层\n（Django+DRF）', ha='center', va='center', fontsize=11, weight='bold', color=C_GREEN_E)
    box(ax, 20, 58, 21, 9, '视图层 View\nREST API 接口\n（认证/路由/响应）', fc=C_GREEN, ec=C_GREEN_E, fs=9.5)
    box(ax, 43, 58, 21, 9, '业务逻辑层 Service\nMLService\n训练/预测/评估', fc=C_GREEN, ec=C_GREEN_E, fs=9.5)
    box(ax, 66, 58, 24, 9, '数据模型层 Model\nDjango ORM\n6 张数据表', fc=C_GREEN, ec=C_GREEN_E, fs=9.5)
    ax.text(50, 50.5, 'Django REST Framework · MVT 模式 · 高内聚低耦合', ha='center', fontsize=9, color='#445566')

    # 数据层
    rect(ax, 6, 22, 88, 18, '', fc='#fbf6f0', ec=C_ORANGE_E)
    ax.text(9, 31, '数据与模型层\n（存储）', ha='center', va='center', fontsize=11, weight='bold', color=C_ORANGE_E)
    box(ax, 22, 27, 19, 8, 'SQLite 数据库\n业务/训练/告警数据', fc=C_ORANGE, ec=C_ORANGE_E, fs=9.5)
    box(ax, 43, 27, 19, 8, 'joblib 模型文件\n五个训练好的模型', fc=C_ORANGE, ec=C_ORANGE_E, fs=9.5)
    box(ax, 64, 27, 24, 8, 'CSV 数据集\nUCI_Credit_Card（30000 条）', fc=C_ORANGE, ec=C_ORANGE_E, fs=9.5)

    arrow(ax, (40, 78), (40, 72.2), 'HTTP / JSON（请求）', color=C_BLUE_E)
    arrow(ax, (60, 72.2), (60, 78), 'HTTP / JSON（响应）', color=C_GREEN_E)
    arrow(ax, (50, 48), (50, 40.5), 'ORM / 文件读写', color=C_ORANGE_E)
    arrow(ax, (50, 40.5), (50, 48), '', color=C_ORANGE_E)
    save(fig, '01-系统总体架构图.png')


# ============ 图2 功能模块结构图 ============
def diagram_modules():
    fig, ax = new_ax(15, 10)
    ax.text(50, 97, '图  系统功能模块结构图', ha='center', fontsize=15, weight='bold')

    box(ax, 36, 86, 28, 7, '银行信贷风险评估\n与可视化预警系统', fc=C_HEAD, ec=C_HEAD, fs=12, tc='white', bold=True)

    mods = [
        ('用户管理', ['用户登录', '退出登录', '权限校验']),
        ('数据管理', ['数据上传', '数据预览', '样本统计']),
        ('模型训练', ['参数配置', '五模型训练', '指标对比/ROC']),
        ('风险预测', ['单条预测', '批量预测', 'SHAP 因素分析']),
        ('风险告警', ['高风险告警', '人工复核', '闭环管理']),
        ('可视化看板', ['统计指标', '图表展示', '报告导出']),
        ('训练历史', ['历史记录', '模型详情', '混淆矩阵']),
    ]
    n = len(mods)
    w = 12.5
    gap = (100 - n * w) / (n + 1)
    centers = []
    for i, (name, subs) in enumerate(mods):
        x = gap + i * (w + gap)
        centers.append(x + w / 2)
        box(ax, x, 68, w, 7, name, fc=C_BLUE, ec=C_BLUE_E, fs=10.5, bold=True)
        for j, s in enumerate(subs):
            box(ax, x, 56 - j * 7, w, 5.6, s, fc=C_GRAY, ec=C_GRAY_E, fs=9)
        arrow(ax, (50, 86), (x + w / 2, 75), color='#8895a2')
    save(fig, '02-系统功能模块结构图.png')


# ============ 图3 ER 图 ============
def diagram_er():
    fig, ax = new_ax(16, 11)
    ax.text(50, 97.5, '图  数据库实体-关系（ER）图', ha='center', fontsize=15, weight='bold')

    def entity(x, y, w, h, name, attrs):
        rect(ax, x, y, w, h, '', fc='#ffffff', ec=C_BLUE_E)
        ax.add_patch(Rectangle((x, y + h - 5), w, 5, fc=C_HEAD, ec=C_BLUE_E))
        ax.text(x + w / 2, y + h - 2.5, name, ha='center', va='center', fontsize=10.5, color='white', weight='bold')
        ax.text(x + w / 2, y + (h - 5) / 2, attrs, ha='center', va='center', fontsize=8.3, color='#1c2c3c', linespacing=1.5)

    w, h = 27, 20
    # 上排三个
    entity(4, 66, w, h, '管理员 AdminUser',
           '用户名 / 密码\n手机号 phone\n角色 role')
    entity(36.5, 66, w, h, '客户信息 CreditCustomer',
           '客户编号 / 信用额度\n性别/教育/婚姻/年龄\n特征JSON / 真实标签\n预测标签 / 预测概率')
    entity(69, 66, w, h, '训练日志 TrainingLog',
           '创建时间 / 数据集\n模型指标 / 模型参数\n特征列 / 混淆矩阵\nROC 数据')
    # 下排三个
    entity(4, 30, w, h, '预测历史 PredictHistory',
           '创建时间\n输入特征 JSON\n预测标签 / 预测概率\n所用模型')
    entity(36.5, 30, w, h, '特征权重 FeatureWeight',
           '模型名称\n计算时间\n权重 JSON')
    entity(69, 30, w, h, '风险告警 RiskAlert',
           '创建时间 / 客户编号\n输入特征 / 预测概率\n模型名称 / 状态\n复核时间 / 复核备注')

    # 业务关系（逻辑关联，虚线）
    arrow(ax, (17.5, 66), (17.5, 50), '执行', color=C_GRAY_E, ls='--')
    arrow(ax, (50, 66), (50, 50), '产生', color=C_GRAY_E, ls='--')
    arrow(ax, (31, 76), (36.5, 76), '导入', color=C_GRAY_E, ls='--')
    arrow(ax, (63.5, 76), (69, 76), '生成', color=C_GRAY_E, ls='--')
    arrow(ax, (31, 40), (36.5, 40), '高风险触发', color=C_RED_E, ls='--')
    ax.text(50, 24, '注：各表未使用物理外键，实体间通过业务逻辑与 JSON 字段建立逻辑关联。',
            ha='center', fontsize=9.5, color='#666')
    save(fig, '03-数据库ER图.png')


# ============ 图4 模型训练流程图 ============
def diagram_train_flow():
    fig, ax = new_ax(10, 13)
    ax.text(50, 98, '图  模型训练业务流程图', ha='center', fontsize=14, weight='bold')

    steps = [
        ('开始', C_GREEN, C_GREEN_E, 'ellipse'),
        ('上传 UCI 数据集（30000 条）', C_BLUE, C_BLUE_E, 'box'),
        ('数据预处理：编码 / 标准化', C_BLUE, C_BLUE_E, 'box'),
        ('划分训练集与测试集（8:2）', C_BLUE, C_BLUE_E, 'box'),
        ('SMOTE 过采样处理类别不平衡', C_ORANGE, C_ORANGE_E, 'box'),
        ('训练五个模型', C_BLUE, C_BLUE_E, 'box'),
        ('测试集评估：7 项指标', C_BLUE, C_BLUE_E, 'box'),
        ('计算混淆矩阵 / ROC / 特征重要性', C_BLUE, C_BLUE_E, 'box'),
        ('保存训练日志与 joblib 模型', C_GREEN, C_GREEN_E, 'box'),
        ('结束', C_GREEN, C_GREEN_E, 'ellipse'),
    ]
    y = 88
    w, h = 56, 6.4
    x = 22
    prev = None
    for i, (t, fc, ec, kind) in enumerate(steps):
        if kind == 'ellipse':
            ax.add_patch(Ellipse((x + w / 2, y + h / 2), w * 0.55, h * 1.25, fc=fc, ec=ec, lw=1.4))
            ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=10.5, weight='bold')
        else:
            box(ax, x, y, w, h, t, fc=fc, ec=ec, fs=10.5)
        if prev is not None:
            arrow(ax, (x + w / 2, prev), (x + w / 2, y + h), color='#33475b')
        prev = y
        y -= 9.2
    save(fig, '04-模型训练流程图.png')


# ============ 图5 风险预测与预警流程图 ============
def diagram_predict_flow():
    fig, ax = new_ax(13, 12)
    ax.text(50, 98, '图  风险预测与预警流程图', ha='center', fontsize=14, weight='bold')

    def ellipse(cx, cy, w, h, t, fc=C_GREEN, ec=C_GREEN_E):
        ax.add_patch(Ellipse((cx, cy), w, h, fc=fc, ec=ec, lw=1.4))
        ax.text(cx, cy, t, ha='center', va='center', fontsize=10, weight='bold')

    ellipse(50, 92, 22, 6, '开始')
    box(ax, 30, 82, 40, 5.6, '录入客户信息 / 选择模型', fc=C_BLUE, ec=C_BLUE_E, fs=10)
    box(ax, 30, 73, 40, 5.6, '模型计算违约概率', fc=C_BLUE, ec=C_BLUE_E, fs=10)
    # 判断菱形
    dia = Polygon([(50, 67), (70, 60), (50, 53), (30, 60)], closed=True, fc=C_ORANGE, ec=C_ORANGE_E, lw=1.4)
    ax.add_patch(dia)
    ax.text(50, 60, '概率分级\n（阈值判断）', ha='center', va='center', fontsize=9.5)

    arrow(ax, (50, 89), (50, 87.6), color='#33475b')
    arrow(ax, (50, 82), (50, 78.6), color='#33475b')
    arrow(ax, (50, 73), (50, 67), color='#33475b')

    # 三个分支
    box(ax, 4, 38, 26, 7, '低风险（<30%）\n正常审批流程', fc=C_GREEN, ec=C_GREEN_E, fs=9.5)
    box(ax, 37, 38, 26, 7, '中风险（30%-70%）\n人工重点关注', fc=C_ORANGE, ec=C_ORANGE_E, fs=9.5)
    box(ax, 70, 38, 26, 7, '高风险（>70%）\n自动生成风险告警', fc=C_RED, ec=C_RED_E, fs=9.5)

    arrow(ax, (38, 57), (17, 45), color=C_GREEN_E, rad=-0.2)
    arrow(ax, (50, 53), (50, 45), color=C_ORANGE_E)
    arrow(ax, (62, 57), (83, 45), color=C_RED_E, rad=0.2)

    box(ax, 70, 26, 26, 6.5, '人工复核：复核通过 / 忽略', fc=C_GRAY, ec=C_GRAY_E, fs=9)
    arrow(ax, (83, 38), (83, 32.5), color='#33475b')
    ellipse(50, 16, 22, 6, '结束')
    arrow(ax, (17, 38), (46, 18), color='#33475b', rad=-0.15)
    arrow(ax, (50, 38), (50, 19), color='#33475b')
    arrow(ax, (83, 26), (55, 18), color='#33475b', rad=0.15)
    save(fig, '05-风险预测与预警流程图.png')


# ============ 图6 系统用例图 ============
def diagram_usecase():
    fig, ax = new_ax(13, 10)
    ax.text(50, 97, '图  系统用例图（UML Use Case）', ha='center', fontsize=14, weight='bold')

    # 系统边界
    ax.add_patch(Rectangle((24, 10), 52, 80, fc='#f7fafd', ec=C_BLUE_E, lw=1.5))
    ax.text(50, 87, '银行信贷风险评估系统', ha='center', fontsize=11, weight='bold', color=C_BLUE_E)

    cases = ['用户登录', '数据上传与管理', '模型训练与配置', '查看训练历史',
             '单条/批量风险预测', '查看可视化看板', '查看风险告警', '告警人工复核']
    y = 80
    for i, c in enumerate(cases):
        cy = y - i * 8.6
        ax.add_patch(Ellipse((50, cy), 34, 6.2, fc=C_BLUE, ec=C_BLUE_E, lw=1.3))
        ax.text(50, cy, c, ha='center', va='center', fontsize=9.8)

    # 参与者（火柴人）
    px = 11
    ax.add_patch(plt.Circle((px, 70), 2.4, fc='none', ec='#222', lw=1.5))
    ax.plot([px, px], [67.6, 58], color='#222', lw=1.5)
    ax.plot([px - 3.4, px + 3.4], [64, 64], color='#222', lw=1.5)
    ax.plot([px, px - 3.2], [58, 51], color='#222', lw=1.5)
    ax.plot([px, px + 3.2], [58, 51], color='#222', lw=1.5)
    ax.text(px, 47.5, '管理员', ha='center', fontsize=10)

    px2 = 89
    ax.add_patch(plt.Circle((px2, 70), 2.4, fc='none', ec='#222', lw=1.5))
    ax.plot([px2, px2], [67.6, 58], color='#222', lw=1.5)
    ax.plot([px2 - 3.4, px2 + 3.4], [64, 64], color='#222', lw=1.5)
    ax.plot([px2, px2 - 3.2], [58, 51], color='#222', lw=1.5)
    ax.plot([px2, px2 + 3.2], [58, 51], color='#222', lw=1.5)
    ax.text(px2, 47.5, '风控审核员', ha='center', fontsize=10)

    for i in range(len(cases)):
        cy = y - i * 8.6
        ax.plot([px + 3.4, 33], [cy, cy], color='#888', lw=1)
        ax.plot([67, px2 - 3.4], [cy, cy], color='#888', lw=1, ls='--')
    save(fig, '06-系统用例图.png')


if __name__ == '__main__':
    diagram_architecture()
    diagram_modules()
    diagram_er()
    diagram_train_flow()
    diagram_predict_flow()
    diagram_usecase()
    print('全部工程图生成完成。')
