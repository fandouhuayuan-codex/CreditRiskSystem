# -*- coding: utf-8 -*-
"""在旧指南 docx 原地重建定稿版：逐文件完整源码 + 落盘实验口径 + 答辩问答。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r'C:\Users\22121\Desktop\CreditRiskSystem'
BACKEND = os.path.join(ROOT, 'backend')
FRONTEND = os.path.join(ROOT, 'frontend')
TARGET = os.path.join(BACKEND, '毕设完整代码版-逐文件详解与答辩指南.docx')

BLACK = RGBColor(0, 0, 0)
doc = Document(TARGET)

# 清空正文主体，保留页面设置 sectPr
body_el = doc.element.body
sectPr = body_el.find(qn('w:sectPr'))
for child in list(body_el):
    if child is not sectPr:
        body_el.remove(child)

sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)


def set_run(run, cn='宋体', size=12, bold=False, en='Times New Roman'):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = BLACK
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)


normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(12)
normal.font.color.rgb = BLACK
normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '宋体')
npf = normal.paragraph_format
npf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
npf.line_spacing = Pt(25)
npf.first_line_indent = Pt(24)
npf.space_before = Pt(0)
npf.space_after = Pt(0)
npf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def setup_heading(name, cn, size, before, after):
    st = doc.styles[name]
    st.font.name = 'Times New Roman'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = BLACK
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), cn)
    pf = st.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(25)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_with_next = True


setup_heading('Heading 1', '黑体', 14, 12, 6)
setup_heading('Heading 2', '黑体', 12, 6, 3)


def h1(t, page_break=False):
    if page_break:
        doc.add_page_break()
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def body(t):
    p = doc.add_paragraph()
    set_run(p.add_run(t), '宋体', 12)
    return p


def bullet(t):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Pt(24)
    set_run(p.add_run(t), '宋体', 12)
    return p


def caption(t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    set_run(p.add_run(t), '黑体', 10.5)


def code_block(abs_path):
    with open(abs_path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    for line in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        r = p.add_run(line if line.strip() else ' ')
        set_run(r, '宋体', 9, en='Consolas')


def set_three_line(table, header_rows=1):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        if edge in ('top', 'bottom'):
            el.set(qn('w:val'), 'single')
            el.set(qn('w:sz'), '12')
        else:
            el.set(qn('w:val'), 'none')
            el.set(qn('w:sz'), '0')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)
    tblPr.append(borders)
    for r in table.rows[:header_rows]:
        for c in r.cells:
            tcPr = c._tc.get_or_add_tcPr()
            tcb = OxmlElement('w:tcBorders')
            b = OxmlElement('w:bottom')
            b.set(qn('w:val'), 'single')
            b.set(qn('w:sz'), '6')
            b.set(qn('w:space'), '0')
            b.set(qn('w:color'), '000000')
            tcb.append(b)
            tcPr.append(tcb)


def add_table(headers, rows, col_widths=None, font_size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, x in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        set_run(p.add_run(x), '宋体', font_size, True)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            c = cells[i]
            c.text = ''
            p = c.paragraphs[0]
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            set_run(p.add_run(str(v)), '宋体', font_size)
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for c in r.cells:
            tcPr = c._tc.get_or_add_tcPr()
            va = OxmlElement('w:vAlign')
            va.set(qn('w:val'), 'center')
            tcPr.append(va)
    if col_widths:
        for r in t.rows:
            for i, w in enumerate(col_widths):
                r.cells[i].width = Cm(w)
    set_three_line(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def file_section(no, title, rel, base, purpose, notes, show_code=True):
    h2(f'{no} {title}')
    body('用途：' + purpose)
    if show_code:
        code_block(os.path.join(base, rel))
    for n in notes:
        bullet(n)


# ============ 封面 ============
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
set_run(p.add_run('基于XGBoost的银行信贷风险评估'), '黑体', 18, True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
set_run(p.add_run('与可视化预警系统设计与实现'), '黑体', 18, True)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
set_run(p.add_run('完整代码版 · 逐文件详解与答辩指南（定稿版）'), '楷体', 14)
for _ in range(3):
    doc.add_paragraph()

cover = [
    ('学生姓名', '杨航'), ('学　　号', '2023102282'),
    ('学　　院', '大数据与计算机学院'), ('专　　业', '数据科学与大数据技术'),
    ('班　　级', '大数据231班'), ('指导教师', '尹兰兰'),
    ('届　　别', '2027届'), ('单位代码', '10605'), ('密　　级', '公开'),
]
ct = doc.add_table(rows=0, cols=2)
ct.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in cover:
    cells = ct.add_row().cells
    cells[0].width = Cm(4)
    cells[1].width = Cm(7)
    cells[0].text = ''
    cells[1].text = ''
    p0 = cells[0].paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.first_line_indent = Pt(0)
    set_run(p0.add_run(k), '宋体', 12, True)
    p1 = cells[1].paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.first_line_indent = Pt(0)
    set_run(p1.add_run(v), '宋体', 12)

# ============ 使用说明 ============
h1('使用说明与定稿口径')
body('本指南按项目最终代码重新核定，逐文件列出当前运行版本的完整源码，并在代码前说明用途、代码后讲清关键逻辑与答辩追问点。文中模型指标、混淆矩阵、风险分级、特征重要性、阈值扫描与逐层方案对照，均来自后端目录下保存的实验结果 JSON，未作主观修改；如与界面旧记录存在出入，以第四部分落盘口径为准。')
bullet('代码口径：后端 21 条路由、6 张数据表、33 维特征、五模型七项指标；前端 8 个页面组件。')
bullet('数据口径：30000 条样本，测试集 6000 条（违约 1327、正常 4673）；上线配置为 SMOTE 0.5、类别权重自适应、参数调参后的最终方案。')
bullet('边界口径：系统定位为本科毕业设计原型，结论表述为“显著缓解类别不平衡”，不宣称彻底解决或零漏判，不宣称可直接用于真实授信决策。')
bullet('阅读顺序：先看每节“用途”，再对照完整源码，最后看逐段解释与答辩问答。')

# ============ 第一部分 后端 ============
h1('第一部分　后端完整代码（Django + DRF）', page_break=True)

h2('1.0 环境准备与工程创建')
body('首次运行按以下顺序创建虚拟环境、安装依赖、创建工程与应用并完成数据库迁移。')
for line in [
    'python -m venv .venv',
    '.venv\\Scripts\\activate',
    'python -m pip install -r requirements.txt',
    'django-admin startproject credit_risk',
    'python manage.py startapp riskapp',
    'python manage.py makemigrations',
    'python manage.py migrate',
]:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Pt(24)
    set_run(p.add_run(line), '宋体', 12, en='Consolas')
bullet('venv 隔离项目依赖；startproject 生成工程配置目录 credit_risk；startapp 生成业务应用 riskapp。')
bullet('makemigrations 把模型变化生成迁移文件，migrate 把迁移同步到 SQLite 数据库。')

file_section('1.1', '工程配置 settings.py', os.path.join('credit_risk', 'settings.py'), BACKEND,
    'Django 工程总配置，决定注册应用、中间件顺序、数据库、跨域、时区、模型目录与自定义用户。',
    [
        'INSTALLED_APPS 注册 rest_framework、corsheaders 与业务应用 riskapp。',
        'MIDDLEWARE 中 CorsMiddleware 置于首位，优先处理前后端跨域请求。',
        'DATABASES 使用 SQLite（db.sqlite3），基于 ORM，后续可平滑切换 MySQL/PostgreSQL。',
        'REST_FRAMEWORK 配置为 AllowAny 且未设置认证类；这是原型阶段的定位，角色字段仅作标识保留，服务端鉴权属第七部分列出的改进项。',
        'CORS_ALLOW_ALL_ORIGINS 允许跨域，CSRF_TRUSTED_ORIGINS 包含前端 5173 端口；TIME_ZONE 为 Asia/Shanghai，USE_TZ 为 True。',
        'MODEL_DIR 指定训练模型存放目录并在启动时自动创建；AUTH_USER_MODEL 指向自定义用户模型 riskapp.AdminUser。',
    ])

file_section('1.2', '工程级路由 credit_risk/urls.py', os.path.join('credit_risk', 'urls.py'), BACKEND,
    '工程根路由：挂载 Django 后台与业务应用接口。',
    ['/admin/ 进入 Django 后台管理；/api/ 下包含 riskapp 的全部业务路由。'])

file_section('1.3', 'WSGI 入口 wsgi.py', os.path.join('credit_risk', 'wsgi.py'), BACKEND,
    'WSGI 应用入口，生产部署时由服务器加载；本地 runserver 调试不直接使用。',
    ['通过 DJANGO_SETTINGS_MODULE 指定工程配置模块，导出 application 对象。'])

file_section('1.4', '应用配置 apps.py', 'riskapp\\apps.py', BACKEND,
    'Django 应用配置类，声明应用名与默认主键类型。',
    ['default_auto_field 使用 BigAutoField；name 为 riskapp。'])

file_section('1.5', '数据模型 models.py（六张表完整代码）', 'riskapp\\models.py', BACKEND,
    '定义系统全部持久化数据表：用户、客户、训练日志、预测历史、特征权重、风险告警。',
    [
        'AdminUser：继承 AbstractUser，含 phone 与 role（admin 管理员 / auditor 风控审核 / viewer 只读，默认 viewer）；重定义 groups 与 user_permissions 避免与原生 User 冲突。',
        'CreditCustomer：customer_id 唯一索引；LIMIT_BAL、SEX、EDUCATION、MARRIAGE、AGE；features_json 保存原始特征字典；label 为真实标签；predicted_label、predicted_proba、predicted_at 为历史保留字段，当前无写入入口；created_at 自动生成。',
        'TrainingLog：保存训练时间、数据集名、五模型指标、参数、特征列、混淆矩阵与 ROC 曲线数据。',
        'PredictHistory：保存单条与批量预测的输入特征、预测标签、概率与模型名。',
        'FeatureWeight：保存指定模型的特征权重字典与计算时间。',
        'RiskAlert：高风险客户告警，含客户标识、输入特征、概率、模型名、状态（pending 待复核 / reviewed 已复核 / ignored 已忽略）、复核时间与备注。',
    ])

file_section('1.6', '后台注册 admin.py', 'riskapp\\admin.py', BACKEND,
    '将六张表注册到 Django 后台，便于在 /admin/ 直接查看与维护数据。',
    ['AdminUser 沿用 UserAdmin 展示与编辑；其余五张表直接注册。'])

file_section('1.7', '序列化器 serializers.py', 'riskapp\\serializers.py', BACKEND,
    'DRF 序列化器，负责模型实例与 JSON 之间的转换。',
    ['客户、训练日志、预测历史、特征权重均使用 ModelSerializer 全字段序列化。',
     'RiskAlertSerializer 额外暴露 status_display，把状态码翻译为中文展示。'])

file_section('1.8', '机器学习核心 ml_service.py（完整代码）', 'riskapp\\ml_service.py', BACKEND,
    '建模与推理的核心服务类，覆盖预处理、特征工程、数据划分、SMOTE 采样、代价敏感、五模型训练评估、模型落盘、推理复用与单样本预测。',
    [
        '预处理：数值列用中位数填充、非数值列填 0；标签列、ID 列与含 default、payment 关键词的列不进入特征。',
        '派生特征（10 个）：在原始 23 个字段基础上由账单、还款与还款状态字段派生，构造成 33 维，除法分母加 1e-6 防止除零，无穷值置 0；派生特征不增加前端录入项，后端预处理统一计算。逐项清单如下：',
        'UTIL_CUR：BILL_AMT1 / LIMIT_BAL，当月账单占授信额度比例，刻画当前资金紧张程度。',
        'UTIL_MEAN：mean(BILL_AMT1…6) / LIMIT_BAL，近 6 期平均额度利用率。',
        'UTIL_MAX：max(BILL_AMT1…6) / LIMIT_BAL，近 6 期峰值额度利用率。',
        'PAY_RATIO：ΣPAY_AMT1…6 / ΣBILL_AMT1…6，六期总体还款比例，反映履约意愿。',
        'PAY_RATIO_1：PAY_AMT1 / |BILL_AMT2|，最近一期还款对上期账单的覆盖比例。',
        'STAT_MEAN：mean(PAY_0, PAY_2…PAY_6)，六期还款状态均值，反映平均逾期程度。',
        'STAT_MAX：max(PAY_0, PAY_2…PAY_6)，六期最严重逾期档位。',
        'STAT_TREND：PAY_0 − PAY_6，近期与早期还款状态之差，看逾期走势。',
        'BILL_TREND：BILL_AMT1 − BILL_AMT6，近期与早期账单额之差，看负债走势。',
        'PAY_TOTAL：ΣPAY_AMT1…6，六期累计还款金额。',
        '数据划分：train_test_split，test_size=0.2，random_state=42，按标签分层抽样；测试集保持真实分布。',
        'SMOTE 过采样：仅作用于训练集，sampling_strategy=0.5，random_state=42；先划分后采样，避免测试集信息泄漏。',
        '类别权重：按训练集负正样本之比计算 scale_pos_weight，用于代价敏感学习；上线配置 spw=2.0。',
        '五个模型：逻辑回归、SVM（probability=False）、随机森林、LightGBM、XGBoost；XGBoost 参数为 n_estimators=300、max_depth=4、learning_rate=0.05、subsample=0.8、colsample_bytree=0.8、scale_pos_weight 取类别权重。',
        '七项指标：accuracy、precision、recall、f1、auc、pr_auc、ks；SVM 无 predict_proba 时用 decision_function 经 sigmoid（Platt 缩放）映射到 [0,1]，不使用 min-max 归一化（单样本时 min=max 会导致概率恒为 0）。',
        '模型落盘：各模型以 .joblib 存入 models 目录，同时保存 scaler_latest.joblib 与 feature_cols_latest.json；for_inference 类方法加载冻结的标准化器与特征列，保证训练与推理特征尺度一致，不在推理阶段重新拟合。',
        'predict_single：先做派生特征、对齐特征列、标准化，再取模型概率；缺列补 0，模型缺失时从模型目录加载最新文件。',
    ])

file_section('1.9', '业务视图 views.py（21 接口完整代码）', 'riskapp\\views.py', BACKEND,
    'REST 视图层，对接前端全部功能请求，只做请求编排与结果组装，算法逻辑下沉到 ml_service。',
    [
        '登录认证：LoginView 按用户名查询并 check_password 校验，通过后返回用户名、角色与本地标识令牌；LogoutView 退出；UserInfoView 返回当前认证状态。',
        '数据管理：FileUploadView 解析 CSV/Excel，识别标签列，bulk_create 每批 500 条；DataPreviewView 分页预览；DeleteAllDataView 清空客户及训练、预测、权重记录；DataStatsView 返回总数、违约数、正常数与最近上传时间。',
        '模型训练：TrainModelsView 组装 DataFrame，调用 MLService 完成预处理、划分、SMOTE 与训练，同步计算五模型 ROC 与混淆矩阵，写入 TrainingLog，并保存 XGBoost 特征权重到 FeatureWeight。',
        '训练历史：TrainingHistoryView 返回最近 20 次训练记录及按 AUC 选出的最优模型。',
        '样本与预测：SampleCustomerView 随机返回一条真实客户记录，可按标签筛选；PredictView 走 for_inference 加载模型与标准化器，按 0.7、0.3 分档，写 PredictHistory，高风险写 RiskAlert；BatchPredictView 逐行批量预测并统计三档数量，告警批量入库，单次最多保留前 500 条。',
        '模型详情：ModelDetailView 优先使用训练时统一口径保存的混淆矩阵与 ROC；旧记录缺字段时回退到 2000 条样本重新划分计算。',
        'SHAP：SHAPView 树模型用 TreeExplainer，非树模型用 KernelExplainer（背景 50 条、nsamples=100）；三维返回数组取违约类第 2 列，按绝对值取前 15 项。',
        '大屏与导出：DashboardDataView 返回指标、特征重要性与类别分布；ExportReportView 用 openpyxl 生成并下载 Excel 评估报告。',
        '告警闭环：AlertListView 支持状态筛选与分页并返回待复核计数；AlertReviewView 标记已复核或已忽略并填写备注；AlertDeleteView 删除单条告警；AlertClearView 按状态或全部清空。',
        '智能助手：ChatAssistantView 调用 assistant_service，返回回答、目标路由与来源标识。',
    ])

file_section('1.10', '应用路由 riskapp/urls.py（21 条路由）', 'riskapp\\urls.py', BACKEND,
    '把 21 条业务路径映射到对应视图，是前后端接口契约的后端一侧。',
    [
        '认证三条：auth/login/、auth/logout/、auth/user/。',
        '数据四条：upload/、preview/、delete-all/、stats/。',
        '训练两条：train/、training-history/。',
        '预测五条：predict/sample/、predict/、batch-predict/、model-detail/<model_name>/、shap/。',
        '大屏与导出两条：dashboard/、export-report/。',
        '告警四条：alerts/、alerts/clear/、alerts/<id>/review/、alerts/<id>/delete/。',
        '助手一条：chat/。',
    ])

file_section('1.11', '智能助手服务 assistant_service.py', 'riskapp\\assistant_service.py', BACKEND,
    '助手服务层：优先调用 DeepSeek 的 OpenAI 兼容接口，无 Key、网络异常或解析失败时回退本地关键词规则。',
    [
        '使用标准库 urllib 请求，不引入额外依赖；统一返回 {answer, target_route, source} 结构。',
        '系统提示词要求模型同时给出回答与目标路由，并强制 JSON 结构化输出。',
        '本地兜底规则按关键词优先匹配，顺序敏感；离线状态下仍可完成系统操作引导与页面导航。',
    ])

file_section('1.12', '助手配置模板 ai_config.example.py', 'riskapp\\ai_config.example.py', BACKEND,
    '助手接口配置模板，可提交到版本库，不含真实密钥。',
    [
        '真实配置保存在 ai_config.py，包含 API Key、接口地址、模型名与超时时间，该文件已加入 .gitignore，不在指南与交付物中展示真实 Key。',
        '使用时复制模板为 ai_config.py，把占位符替换为真实 Key；也可通过环境变量 DEEPSEEK_API_KEY 提供。',
    ])

file_section('1.13', '后端依赖 requirements.txt', 'requirements.txt', BACKEND,
    '后端全部 Python 依赖及锁定版本，安装命令为 python -m pip install -r requirements.txt。',
    [
        'Web 框架：Django 6.1、djangorestframework 3.18.0、django-cors-headers 4.9.0。',
        '数据处理：pandas 2.3.1、numpy 2.3.2、openpyxl 3.1.5。',
        '机器学习：scikit-learn 1.9.0、scipy 1.18.0、xgboost 3.4.1、lightgbm 4.7.0、imbalanced-learn 0.14.2、joblib 1.5.3。',
        '可解释性：shap 0.52.0；部署可选：uvicorn 0.52.3。',
    ])

# ============ 第二部分 前端 ============
h1('第二部分　前端完整代码（Vue3 + Vite）', page_break=True)

h2('2.0 工程创建与依赖')
body('前端基于 Vue3 + Vite + Vue Router 4 + Element Plus + Axios + ECharts 5。进入 frontend 目录后执行 npm install 安装依赖，npm run serve 启动开发服务；若报 ERESOLVE 依赖冲突，改用 npm install --legacy-peer-deps。')
file_section('2.1', '入口 main.js', os.path.join('src', 'main.js'), FRONTEND,
    '应用入口，创建 Vue 实例并注册路由与 Element Plus。',
    ['依次挂载 router 与 ElementPlus 插件，引入 Element Plus 样式表，最后挂载到 #app。'])

file_section('2.2', '路由 router/index.js', os.path.join('src', 'router', 'index.js'), FRONTEND,
    '路由表与登录守卫，定义 8 个页面路径与未登录跳转规则。',
    [
        '/login 为公开页面（meta.public），其余路由在 beforeEach 中检查 localStorage 的 auth_token，无标识时跳转登录页。',
        '路由：/ 仪表盘、/upload 数据管理、/train 模型训练、/predict 风险预测、/alerts 告警中心、/history 训练历史、/model/:model_name 模型详情。',
    ])

file_section('2.3', '接口封装 api/index.js', os.path.join('src', 'api', 'index.js'), FRONTEND,
    'Axios 实例与全部接口调用封装，统一基础地址与超时。',
    [
        'baseURL 为 http://localhost:8000/api/，超时 600000 毫秒；文件上传使用 FormData 并设置 multipart 类型。',
        '共封装 20 个 Axios 调用；报告导出通过 getExportReportUrl 返回直连 URL，由浏览器直接下载，不走 Axios 实例。',
    ])

file_section('2.4', '主布局 App.vue', os.path.join('src', 'App.vue'), FRONTEND,
    '全局侧边栏布局、菜单导航与告警角标，子页面通过路由出口渲染。', [])

file_section('2.5', '登录页 Login.vue', os.path.join('src', 'views', 'Login.vue'), FRONTEND,
    '登录表单页，提交账号密码到 auth/login/，成功后保存本地标识并进入系统。', [])

file_section('2.6', '数据管理 Upload.vue', os.path.join('src', 'views', 'Upload.vue'), FRONTEND,
    '数据集上传、预览前若干条记录与样本统计，支持清空全部数据。', [])

file_section('2.7', '模型训练 Train.vue', os.path.join('src', 'views', 'Train.vue'), FRONTEND,
    'SMOTE 比例等参数配置，触发五模型训练，展示指标表与采样前后类别分布对比。', [])

file_section('2.8', '风险预测 Predict.vue', os.path.join('src', 'views', 'Predict.vue'), FRONTEND,
    '单条与批量预测，展示风险等级、违约概率与 SHAP 特征贡献。', [])

file_section('2.9', '模型详情 ModelDetail.vue', os.path.join('src', 'views', 'ModelDetail.vue'), FRONTEND,
    '按模型展示七项指标、混淆矩阵、ROC 曲线与特征重要性。', [])

file_section('2.10', '训练历史 TrainingHistory.vue', os.path.join('src', 'views', 'TrainingHistory.vue'), FRONTEND,
    '历次训练记录对比，并提供进入模型详情的入口。', [])

file_section('2.11', '风险告警 Alert.vue', os.path.join('src', 'views', 'Alert.vue'), FRONTEND,
    '告警列表状态筛选、分页、复核/忽略、单条删除与一键清空。', [])

file_section('2.12', '可视化大屏 Dashboard.vue', os.path.join('src', 'views', 'Dashboard.vue'), FRONTEND,
    '数据统计卡片、五模型 AUC 对比、违约占比、特征重要性与模型雷达图。', [])

file_section('2.13', '智能助手组件 ChatAssistant.vue', os.path.join('src', 'components', 'ChatAssistant.vue'), FRONTEND,
    '可拖动悬浮助手，调用 chat/ 接口问答并按返回的目标路由跳转页面。', [])

# ============ 第三部分 联调运行 ============
h1('第三部分　系统联调与运行', page_break=True)

h2('3.1 启动后端')
body('进入 backend 目录，使用项目虚拟环境的 Python 解释器：')
for line in [
    '.venv\\Scripts\\activate',
    'python manage.py makemigrations',
    'python manage.py migrate',
    'python manage.py runserver 0.0.0.0:8000',
]:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Pt(24)
    set_run(p.add_run(line), '宋体', 12, en='Consolas')
bullet('看到 Starting development server at http://0.0.0.0:8000/ 即启动成功；修改视图、路由或模型后需重启 runserver。')

h2('3.2 启动前端')
body('新开终端（后端保持运行），进入 frontend 目录：npm install 后执行 npm run serve。前端通过 Axios 以 http://localhost:8000/api/ 访问后端。')

h2('3.3 登录账号与访问地址')
add_table(
    ['项目', '内容'],
    [
        ['前端访问地址', 'http://localhost:5173'],
        ['后端接口地址', 'http://localhost:8000/api/'],
        ['演示账号一', 'admin / admin123'],
        ['演示账号二', 'localhost / 123456'],
        ['账号角色', '两个账号 role 字段均为 viewer（只读），密码校验实测通过'],
    ],
    col_widths=[3.6, 12.4])

h2('3.4 完整业务闭环')
body('登录 → 数据管理上传数据集并预览统计 → 模型训练等待五模型完成 → 大屏与模型详情查看指标、混淆矩阵、ROC 与特征重要性 → 风险预测做单条或批量预测，查看分档与 SHAP 贡献 → 高风险记录自动进入告警中心 → 告警复核、忽略或删除 → 导出 Excel 评估报告。')

h2('3.5 软件工程设计图清单')
add_table(
    ['编号', '图名'],
    [
        ['01', '系统总体架构图'], ['02', '系统功能模块结构图'], ['03', '数据库 ER 图'],
        ['04', '模型训练流程图'], ['05', '风险预测与预警流程图'], ['06', '系统用例图'],
    ],
    col_widths=[2.0, 10.0])

# ============ 第四部分 实验数据 ============
h1('第四部分　实验数据与结果口径（落盘数据）', page_break=True)
body('本章数字来自后端实验结果 JSON，为上线配置（SMOTE 0.5、类别权重自适应、参数调参、33 维特征）下的实测结果；除特别注明外，指标在 6000 条测试集上计算，保留四位小数。')

h2('4.1 数据集与划分')
bullet('样本总量 30000 条；测试集 6000 条，其中违约 1327 条、正常 4673 条。')
bullet('训练集采样前：正常 18691 条、违约 5309 条；SMOTE 0.5 采样后：正常 18691 条、违约 9345 条。')
bullet('特征维数：原始 23 维加 10 个派生特征，共 33 维。')

h2('4.2 五模型七项指标对比')
add_table(
    ['模型', '准确率', '精确率', '召回率', 'F1', 'AUC', 'PR-AUC', 'KS'],
    [
        ['逻辑回归', '0.8012', '0.5626', '0.4537', '0.5023', '0.7242', '0.4960', '0.3924'],
        ['SVM', '0.8075', '0.5870', '0.4371', '0.5011', '0.7312', '0.5038', '0.3912'],
        ['随机森林', '0.8052', '0.5853', '0.4084', '0.4811', '0.7571', '0.5291', '0.3935'],
        ['LightGBM', '0.8173', '0.6351', '0.4092', '0.4977', '0.7735', '0.5564', '0.4164'],
        ['XGBoost', '0.7805', '0.5033', '0.5735', '0.5361', '0.7785', '0.5626', '0.4250'],
    ],
    col_widths=[2.4, 1.9, 1.9, 1.9, 1.7, 1.9, 2.0, 1.7])
body('XGBoost 在召回率、F1、AUC、PR-AUC、KS 五项上为五模型最高；准确率与精确率不是最高，原因与选型理由见第六部分问答。')

h2('4.3 XGBoost 混淆矩阵（0.5 决策阈值）')
add_table(
    ['', '预测正常', '预测违约'],
    [['实际正常', 'TN = 3922', 'FP = 751'], ['实际违约', 'FN = 566', 'TP = 761']],
    col_widths=[3.2, 6.4, 6.4])
body('该混淆矩阵对应 0.5 阈值下的分类结果；风险分级展示使用 0.7 与 0.3 两档阈值，口径不同，论文中不得混用。')

h2('4.4 三档风险分级结果（高危线 0.7，中风险下限 0.3）')
add_table(
    ['风险档位', '客户数', '其中违约', '说明'],
    [
        ['高风险（≥0.7）', '733', '492', '高风险档精确率 67.12%，自动生成告警'],
        ['中风险（0.3–0.7）', '2583', '600', '转人工复核'],
        ['低风险（<0.3）', '2684', '235', '低风险档仍有 235 条违约被漏判'],
    ],
    col_widths=[3.6, 2.4, 2.4, 7.6])
bullet('违约覆盖率（召回口径）：82.29%；漏判 235 条。')
bullet('需处置客户（高风险 + 中风险）共 3316 条，占测试集 55.27%。')

h2('4.5 特征重要性 TOP10（XGBoost）')
add_table(
    ['排名', '特征', '权重'],
    [
        ['1', 'STAT_MAX', '0.2228'], ['2', 'PAY_0', '0.1032'], ['3', 'STAT_MEAN', '0.0654'],
        ['4', 'EDUCATION', '0.0568'], ['5', 'PAY_5', '0.0331'], ['6', 'PAY_6', '0.0310'],
        ['7', 'PAY_TOTAL', '0.0308'], ['8', 'LIMIT_BAL', '0.0289'], ['9', 'MARRIAGE', '0.0280'],
        ['10', 'SEX', '0.0265'],
    ],
    col_widths=[2.0, 6.0, 4.0])
body('贡献最高的是派生特征 STAT_MAX（还款状态类字段的最大值），其次为最近一期还款状态 PAY_0；论文正文统一使用四位小数展示。')

h2('4.6 基线到最终方案对照')
add_table(
    ['方案', '特征维数', 'AUC', '0.5 阈值召回', '0.7 阈值召回', '高风险告警', '覆盖率(0.3)', '漏判'],
    [
        ['A 基线：SMOTE 0.5 默认参数', '23', '0.7589', '0.4009', '0.2442', '461', '0.5727', '567'],
        ['H 最终：33 维 + 类别权重 + 调参', '33', '0.7785', '0.5735', '0.3708', '733', '0.8229', '235'],
    ],
    col_widths=[4.0, 1.8, 1.7, 2.0, 2.0, 1.8, 1.9, 1.6], font_size=8.5)
body('相对基线，覆盖率由 57.27% 提升到 82.29%，提升 25.02 个百分点；漏判由 567 条降到 235 条，减少 332 条。提升来自 33 维特征工程、类别权重自适应与参数调参的叠加，SMOTE 作为中期承诺的流程项保留在训练链路中。')

h2('4.7 阈值扫描对照（高危线 0.7 固定，仅下调中风险下限）')
add_table(
    ['中风险下限', '违约覆盖率', '漏判数', '需处置占比'],
    [
        ['0.50', '0.5735', '566', '0.2520'],
        ['0.30（上线）', '0.8229', '235', '0.5527'],
        ['0.25', '0.8832', '155', '0.6523'],
        ['0.20', '0.9277', '96', '0.7512'],
    ],
    col_widths=[3.2, 3.2, 2.8, 3.2])
body('继续下调阈值可进一步降低漏判，但需人工复核的客户比例快速上升；0.20 阈值下漏判可降到 96 条，却要处置 75.12% 的客户，业务上不可行。上线阈值在召回与复核工作量之间取折中。')

h2('4.8 无采样对照（33 维，代价敏感 + 调参）')
add_table(
    ['配置', '覆盖率(0.3)', '漏判', '高风险告警', '说明'],
    [
        ['无采样，代价敏感 + 调参', '0.8711', '171', '932', '漏判略少，但告警量更大、精确率更低'],
        ['上线配置：SMOTE 0.5 + 类别权重 + 调参', '0.8229', '235', '733', '告警规模更可控，保留 SMOTE 流程项'],
    ],
    col_widths=[5.0, 2.4, 2.0, 2.4, 4.2], font_size=8.5)

# ============ 第五部分 不平衡结论 ============
h1('第五部分　类别不平衡结论与开题一致性', page_break=True)

h2('5.1 实际采取的措施')
bullet('先按标签分层划分训练集与测试集，再仅对训练集做 SMOTE 过采样，测试集保持真实分布。')
bullet('按负正样本之比设置 XGBoost 的 scale_pos_weight，做代价敏感学习。')
bullet('构造 10 个派生特征，补充额度利用率、还款比例、状态趋势等信息。')
bullet('以召回率、AUC、PR-AUC、KS 等对不平衡更敏感的指标评估，不只看准确率。')

h2('5.2 缓解到什么程度')
body('相对基线，违约客户识别覆盖率由 57.27% 提升到 82.29%，漏判由 567 条降到 235 条；XGBoost 召回率 0.5735、PR-AUC 0.5626、KS 0.4250，在五模型中处于首位。但问题并未根治：0.5 阈值下仍有 566 条违约漏判、751 条正常客户被误判；0.3 分级口径下仍有 235 条违约落在低风险档。论文与答辩中统一表述为“显著缓解、未根治”，不使用“完全解决”“零漏判”等说法。')

h2('5.3 为什么无法在本数据集上根治')
body('可从两层理解。一是数据天花板：现有特征中正常客户与违约客户存在重叠，缺少收入、负债、征信记录、历史行为流水等强判别变量，标签本身也可能存在噪声；多组对照实验都无法把漏判压到接近零，说明在现有数据条件下存在识别上限。二是业务折中：阈值扫描显示，单纯压低阈值可以把覆盖率提高到 92.77%、漏判降到 96 条，但需要复核 75.12% 的客户，复核成本不可接受；风险模型本身是在漏判与误报之间做权衡。')

h2('5.4 与开题报告承诺的一致性')
body('开题与中期报告承诺的研究内容是“处理类别不平衡、规范采样与验证流程、提升少数类识别效果”，并未承诺彻底消除不平衡或做到零漏判。对照承诺逐项落地如下：')
add_table(
    ['开题承诺', '落地情况'],
    [
        ['针对不平衡构建 XGBoost 建模并调参', '已实现：类别权重自适应 + 参数调参，XGBoost 召回、PR-AUC、KS 为五模型第一'],
        ['完成数据预处理与特征工程', '已实现：缺失值填充、33 维特征构造、标准化'],
        ['规范采样验证流程', '已实现：先分层划分后 SMOTE，仅训练集采样，测试集保持真实分布'],
        ['规范采样与模型评估', '已实现：七项指标评估，留存五模型对照、混淆矩阵、ROC、特征重要性'],
    ],
    col_widths=[5.6, 10.4])

# ============ 第六部分 答辩问答 ============
h1('第六部分　答辩高频问答与参考口径', page_break=True)


def qa(q, a_list):
    h2(q)
    for a in a_list:
        body(a)


qa('1. 为什么最终选择 XGBoost？LightGBM 的准确率和精确率不是更高吗？', [
    'LightGBM 准确率 0.8173、精确率 0.6351 更高，但召回率只有 0.4092，意味着更多违约客户被漏掉；XGBoost 召回率 0.5735，在风控最关键的漏判控制上更优。本课题目标是降低违约漏判、辅助预警，因此选召回与排序能力更符合业务目标的 XGBoost；其 AUC、PR-AUC、KS 同样为五模型第一，且与 SHAP 工具链结合更成熟。',
])

qa('2. 为什么 XGBoost 的准确率在五个模型里最低？', [
    '在类别不平衡数据下，准确率会被占多数的正常客户拉高：只要模型倾向于判正常，整体准确率就不低，但会漏掉违约客户。本系统给 XGBoost 设置了类别权重，决策边界向少数类（违约）倾斜，会把一部分正常客户误判为违约，因此误报增多，整体准确率被拉低。',
    '风控场景更看重违约客户能不能被识别出来，应主要看召回率、AUC、PR-AUC、KS 等指标。XGBoost 的召回率 0.5735、F1 0.5361、AUC 0.7785、PR-AUC 0.5626、KS 0.4250，均为五模型第一。',
    '代价是精确率偏低（0.5033），即预警名单里有一部分是误报。系统定位是辅助预警、供人工复核，不是自动拒贷，因此优先控制漏判、接受一定误报是合理的业务选择。',
])

qa('3. 类别不平衡问题解决了吗？', [
    '结论是显著缓解、未根治。相对基线，违约覆盖率由 57.27% 提升到 82.29%，漏判由 567 条降到 235 条；但 0.5 阈值下仍有 566 条违约漏判、751 条误报，0.3 分级口径下仍有 235 条违约落在低风险档。',
    '提升来自 33 维特征工程、类别权重自适应和参数调参的叠加，SMOTE 是按中期承诺保留在流程中的采样项。不能表述为“完全解决不平衡”。',
])

qa('4. 是不是这个数据集就只能做到这个地步，无法根本解决？', [
    '可以分两层回答。数据层面：现有字段之间特征重叠明显，缺少收入、负债、征信、行为流水等强变量，标签也可能有噪声，多组对照实验都无法把漏判压到接近零，说明在现有数据条件下存在识别上限。',
    '业务层面：阈值扫描证明，继续下调阈值可以把覆盖率提到 92.77%、漏判降到 96 条，但要复核 75.12% 的客户，业务不可行。模型本质是在漏判和误报之间权衡，不是单纯靠换模型就能消除。',
])

qa('5. 你的方案和开题报告一致吗？', [
    '一致。开题和中期承诺的是处理不平衡、规范采样验证流程、提升少数类识别，没有承诺彻底解决或零漏判。四项承诺——XGBoost 不平衡建模与调参、预处理与特征工程、先划分后采样、规范采样与评估——都已在系统中落地，见 5.4 对照表。',
])

qa('6. 类别不平衡具体是怎么处理的？', [
    '违约样本约占 22%。先按标签分层划分训练集与测试集，再在训练集上用 SMOTE 对少数类插值合成，严格遵循“先划分、后采样”，测试集保持真实分布；同时用负正样本之比设置类别权重做代价敏感学习，并以召回率、KS、PR-AUC 等对不平衡更敏感的指标评估，避免只看准确率带来的误导。',
])

qa('7. 遇到过 AUC 等于 1 的情况吗？是什么原因？', [
    '遇到过，本质是标签泄漏——标签列被当成特征送入模型。系统在预处理时自动识别并排除含 default、payment 的列和 ID 列，从源头避免泄漏；修复后 AUC 回到合理区间（XGBoost 0.7785）。使用自定义数据集时，应确保标签列名包含上述关键词。',
])

qa('8. 混淆矩阵和指标表为什么必须对得上？你是怎么保证的？', [
    '指标由混淆矩阵和概率排序共同计算，两者口径不一致会出现“指标好看但矩阵对不上”的问题。训练时一次性保存五模型的指标、混淆矩阵与 ROC 数据到 TrainingLog；模型详情接口优先读取这套统一口径的保存结果，只有旧记录缺字段时才回退重算，从而保证界面展示与落盘指标自洽。',
])

qa('9. 测试集是不是每次都是 6000 条？在哪里规定的？', [
    '是。ml_service 的 train_test_split 固定 test_size=0.2、random_state=42 并按标签分层；30000 条样本按 0.2 划分得到 6000 条测试集，其中违约 1327 条、正常 4673 条。固定随机种子保证每次划分结果可复现。',
])

qa('10. 数据集没有缺失值，是不是没做数据预处理？为什么代码里还写 fillna？', [
    '不是没做预处理。这份 UCI 数据集由发布方清洗过，逐列检查 30000 行、23 个特征缺失数全部为 0，属于数据源特性。代码中的缺失处理是防御性设计：数值列用中位数填充、非数值列填 0，中位数相比均值更抗极端值。真实业务数据普遍存在漏填与系统异常，保留该逻辑可保证接入含缺失的新数据时仍能运行，体现通用性与健壮性。',
])

qa('11. AUC、召回率、精确率、F1、PR-AUC、KS 分别是什么？', [
    '准确率：整体判断正确的样本占比，不平衡时容易被多数类拉高。精确率：被预警为违约的客户中真正违约的比例。召回率：所有真正违约客户中被识别出来的比例，风控中最关注少漏判。F1：精确率与召回率的调和平均。AUC：ROC 曲线下面积，衡量整体区分能力，0.5 为随机、1 为完美。PR-AUC：精确率-召回率曲线下面积，类别不平衡时比 ROC-AUC 更敏感。KS：真正例率与假正例率的最大差值，衡量模型最大区分度。',
])

qa('12. 为什么用 SQLite 而不是 MySQL？', [
    '系统定位是单机原型验证，数据量约三万条，SQLite 零配置、便于演示和复现。数据访问基于 Django ORM，迁移到 MySQL 或 PostgreSQL 只需修改数据库配置并重新迁移，业务代码不需要改动。',
])

qa('13. 六张表之间为什么没有物理外键？会有影响吗？', [
    '这是一次有意的设计取舍，不影响功能正确性。一是大量数据以 JSON 字段存储半结构化原始行，字段形态不固定，不适合做强约束；二是表间关系更多是业务流程关系（导入产生客户、训练产生日志、预测产生告警），而非严格实体引用；三是用 customer_id 等逻辑外键可降低耦合，便于批量导入、一键清空与反复重训，避免外键级联导致删除受限。数据一致性由服务层与视图层保证，生产化时可在核心表补充物理外键与事务约束。',
])

qa('14. 一条客户数据从输入到出结果的完整流程？', [
    '前端录入或抽样载入特征，POST 到预测接口；后端通过 for_inference 加载冻结的标准化器与特征列，先做派生特征、对齐特征列、标准化，再用加载的模型输出违约概率；按 0.7、0.3 分档，写入预测历史；概率不低于 0.7 的自动生成告警；结果返回前端展示，必要时调用 SHAP 给出特征贡献。',
])

qa('15. 高/中/低三档阈值是怎么定的？', [
    '结合业务经验设定：概率不低于 0.7 判高风险并自动告警，0.3 到 0.7 为中风险转人工复核，低于 0.3 为低风险。4.7 的阈值扫描说明阈值在召回与复核工作量之间折中；原型中阈值可在预测页面调整，适配不同风险偏好。',
])

qa('16. SHAP 是什么？为什么用它？', [
    'SHAP 基于博弈论 Shapley 值，把单次预测结果分解到每个特征上，量化各特征对结果的正向或负向贡献。它缓解了复杂模型的“黑箱”问题，让风控决策可解释、可审计。树模型用 TreeExplainer，非树模型用 KernelExplainer，最终取贡献绝对值前 15 项。',
])

qa('17. 前后端怎么交互，跨域怎么解决？', [
    '前端用 Axios 以 JSON 调用后端 REST 接口，后端用 django-cors-headers 配置跨域允许；前后端通过接口契约解耦，可独立开发部署。报告导出为浏览器直连 URL 下载，不走 Axios 实例。',
])

qa('18. 系统在设计上如何体现软件工程的思想和方法？', [
    '主要体现在四个方面：一是架构上采用三层 B/S 结构，前端 Vue3、后端 Django 加 DRF、SQLite 持久层职责清晰；二是代码分层，视图层只做请求编排，ml_service 封装算法全流程，models 负责持久化，serializers 负责数据转换，符合单一职责与高内聚低耦合；三是按软件工程全流程产出设计图，覆盖需求分析、总体设计、详细设计与实现各阶段；四是工程规范，接口以 REST 契约解耦、密钥与代码分离、关键路径具备防御性设计与离线兜底。',
])

qa('19. 智能助手是怎么实现的？断网了怎么办？', [
    '后端通过标准库 urllib 以 OpenAI 兼容协议调用 DeepSeek，系统提示词让模型同时输出答案与目标路由，并强制 JSON 结构化；密钥放在后端配置、不暴露给前端，真实配置已加入 .gitignore。当网络异常或密钥无效时，自动回退本地关键词规则，仍可完成系统操作与页面导航，保证演示稳定。',
])

qa('20. 为什么要在毕设里接入大模型？会影响主模型吗？', [
    '接入大模型是为了解决原型系统的使用门槛问题：新用户不清楚功能入口与操作顺序，只能依赖说明书。智能助手提供通用问答与页面导航两条能力，把说明书变成可对话的引导。它属于辅助增强模块，不参与核心风险预测链路，主模型仍是 XGBoost，不影响论文主线与实验结论。论文中放在系统实现章节作为扩展功能，重点写第三方 API 集成、提示词工程、结构化输出、密钥安全与离线兜底。',
])

qa('21. 系统还有哪些不足，后续怎么改进？', [
    '原型阶段的不足：接口层未做服务端鉴权，角色仅存标识；特征以现有字段为主，缺少收入、负债、征信、行为流水等强变量；没有模型在线更新与监控机制；SQLite 不适合高并发。后续可补充接口鉴权与权限、接入更多风险变量、增加模型更新与效果监控、引入分箱与交叉特征，并尝试深度学习模型与更多可解释性方法。',
])

qa('22. 为什么要构造这 10 个派生特征？分别反映什么？', [
    '原始字段是六期账单、还款额与还款状态的并列记录，模型需要自行组合才能看出额度利用率、履约比例和时间走势；因此在预处理阶段显式构造三类派生特征。比例型：UTIL_CUR（当月账单/额度）、UTIL_MEAN（六期账单均值/额度）、UTIL_MAX（六期账单峰值/额度）、PAY_RATIO（六期还款总额/账单总额）、PAY_RATIO_1（最近一期还款/上期账单），刻画额度占用与还款覆盖。',
    '统计型：STAT_MEAN（六期还款状态均值）反映平均逾期程度，STAT_MAX（六期状态最大值）反映最严重逾期档位；趋势型与总量：STAT_TREND（近期状态减早期状态）看逾期走势，BILL_TREND（近期账单减早期账单）看负债走势，PAY_TOTAL（六期累计还款金额）反映总体还款规模。',
    '这些特征不增加前端录入项，由后端预处理统一计算，分母加 1e-6 防止除零、无穷值置 0。基线对照显示，23 维到 33 维后召回率 0.4009→0.5735、违约覆盖率 57.27%→82.29%，STAT_MAX、STAT_MEAN、PAY_TOTAL 进入特征重要性前列。',
])

# ============ 第七部分 边界 ============
h1('第七部分　已知边界与后续改进', page_break=True)
body('以下条目是当前系统的真实边界，答辩与论文中应如实说明，不作为功能缺陷夸大，也不在论文中掩盖。')
bullet('鉴权边界：DRF 配置为 AllowAny、未配置服务端认证类，角色字段仅存标识；前端守卫只校验本地令牌。生产环境需补充 Token 或会话鉴权与接口级权限。')
bullet('告警数据残留：告警表包含历史批量预测与测试残留记录，部分概率并非当前模型产出；论文只展示告警列表形态，不引用具体告警概率与告警总数。')
bullet('批量告警上限：批量预测单次入库告警最多保留前 500 条。')
bullet('历史保留字段：CreditCustomer 的 predicted_label、predicted_proba、predicted_at 当前无写入入口；预测结果写入 PredictHistory 与 RiskAlert。')
bullet('预测历史页面：前端暂未提供预测历史查询页，PredictHistory 仅入库。')
bullet('旧记录兼容：早期训练记录缺少混淆矩阵或 ROC 字段时，模型详情接口回退到 2000 条样本重新划分计算。')
bullet('构建警告：前端打包体积超过 500kB 仅为构建警告，不影响功能。')
bullet('版本管理：本地环境无 git 可执行文件，本轮改动未提交；GitHub 仓库仍为私有。')

h2('7.1 后续改进方向')
bullet('数据库迁移到 MySQL/PostgreSQL，补充连接池与高并发支持。')
bullet('落地接口鉴权与按角色的功能权限，补齐预测历史查询页面。')
bullet('接入收入、负债、征信、交易流水等强变量，做分箱、WOE 与交叉特征。')
bullet('增加模型定期重训练、效果监控与漂移检测，完善在线更新机制。')
bullet('补充 LIME 等可解释性方法，与 SHAP 对照；尝试梯度提升之外的模型路线对比。')

# ============ 附录 ============
h1('附录：论文截图与设计图对应清单', page_break=True)
body('下表为本系统论文引用的界面截图与设计图清单；截图由作者本人在运行中的系统上截取。论文引用界面数值时以第四部分落盘口径为准，告警列表不引用具体概率与总数。')

h2('附.1 实验数据与界面截图（实验数据截图目录）')
add_table(
    ['文件名', '用途'],
    [
        ['登录页.png', '登录卡片与默认账号标注'],
        ['数据上传.png', '数据集总量 30000、违约 6636、正常 23364，预览前 10 条'],
        ['五模型指标对比图.png', '五模型七项指标表，标注最佳模型 XGBoost AUC 0.7785'],
        ['ROC曲线图.png', '五模型 ROC 曲线与随机猜测虚线'],
        ['混淆矩阵（XGBoost）.png', 'TN 3922 / FP 751 / FN 566 / TP 761（0.5 阈值）'],
        ['特征重要性TOP10(XGBoost).png', 'TOP10 特征权重，STAT_MAX 0.2228 居首'],
        ['SMOTE 采样前后训练集类别分布对比.png', '正常 18691 不变，违约 5309 增至 9345'],
        ['单条高风险客户.png', '客户实际违约，高风险，XGBoost'],
        ['单条低风险客户.png', '客户实际正常，低风险，XGBoost'],
        ['高风险客户预警列表.png', '告警列表形态展示，不引用具体概率与总数'],
        ['仪表盘1.png', '首屏统计与 AUC 对比，AUC 0.7785'],
        ['仪表盘2.png', '特征重要性与模型雷达图'],
    ],
    col_widths=[6.4, 9.6], font_size=9)

h2('附.2 软件工程设计图（软件工程设计图目录）')
add_table(
    ['编号', '图名'],
    [
        ['01', '系统总体架构图'], ['02', '系统功能模块结构图'], ['03', '数据库 ER 图'],
        ['04', '模型训练流程图'], ['05', '风险预测与预警流程图'], ['06', '系统用例图'],
    ],
    col_widths=[2.0, 10.0])

doc.save(TARGET)
print('saved:', TARGET)
