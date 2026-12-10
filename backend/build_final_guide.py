# -*- coding: utf-8 -*-
"""生成《毕设最终版-代码流程与答辩指南》Word：与最终代码、落盘实验数据一致。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r'C:\Users\22121\Desktop\CreditRiskSystem'
OUT = os.path.join(ROOT, '毕设最终版-代码流程与答辩指南.docx')

BLACK = RGBColor(0, 0, 0)
doc = Document()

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
    return p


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
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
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
set_run(p.add_run('毕设最终版 · 代码流程与答辩指南'), '楷体', 14)
for _ in range(3):
    doc.add_paragraph()

cover_rows = [
    ('学生姓名', '杨航'),
    ('学　　号', '2023102282'),
    ('学　　院', '大数据与计算机学院'),
    ('专　　业', '数据科学与大数据技术'),
    ('班　　级', '大数据231班'),
    ('指导教师', '尹兰兰'),
    ('届　　别', '2027届'),
    ('单位代码', '10605'),
    ('密　　级', '公开'),
]
ct = doc.add_table(rows=0, cols=2)
ct.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in cover_rows:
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
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
set_run(p.add_run('本指南与项目最终代码、落盘实验数据一一对应，供作者复盘系统实现与答辩准备使用。'), '宋体', 10.5)

# ============ 文档说明 ============
h1('文档说明与定稿口径')
body('本指南在两份旧版“全流程拆解版”“完整代码版”指南基础上，按当前项目最终代码与落盘实验数据重新核定，替代旧版文档。文中所有模型指标、混淆矩阵、风险分级、特征重要性、阈值扫描与逐层方案对照，均来自后端目录下保存的实验结果 JSON，未作主观修改；如与界面旧记录存在出入，以本指南第四部分的落盘口径为准。')
body('需要先说明的口径边界：本系统定位为本科毕业设计原型，采用 Django（DRF）后端、Vue3 前端与 SQLite 数据库；实验结论围绕“在给定数据集与原型约束下，相对基线显著提升少数类识别”展开，不宣称模型已彻底解决类别不平衡，也不宣称可直接用于真实授信决策。')
bullet('代码口径：后端 21 条路由、6 张数据表、33 维特征、五模型七项指标；前端 8 个页面组件。')
bullet('数据口径：30000 条样本，测试集 6000 条（违约 1327、正常 4673）；上线配置为 SMOTE 0.5、类别权重自适应、参数调参后的最终方案。')
bullet('使用顺序：系统定稿并核对截图后，再依据系统实现与开题报告撰写论文正文；论文数据以本指南第四部分为准。')

# ============ 第1章 系统概述 ============
h1('一、系统概述', page_break=True)

h2('1.1 选题与研究内容')
body('本课题面向银行信贷业务中客户违约风险识别与预警需求，基于 XGBoost 为主、逻辑回归、支持向量机、随机森林、LightGBM 横向对比的建模路线，完成数据上传、特征工程、模型训练与评估、单条与批量风险预测、SHAP 可解释性分析、高风险告警与人工复核闭环，以及可视化大屏展示，并导出 Excel 模型评估报告。')
body('研究内容包括：一是对原始 23 个字段做预处理与派生特征构造；二是在严格“先划分、后采样”的流程下处理类别不平衡；三是训练五个模型并按准确率、精确率、召回率、F1、AUC、PR-AUC、KS 七项指标横向比较；四是实现“预测—分档—告警—复核”的业务闭环与可视化。')

h2('1.2 功能清单')
add_table(
    ['模块', '功能说明'],
    [
        ['登录认证', '账号密码校验，前端路由守卫校验本地登录标识；用户角色字段保留管理员、风控审核、只读三类标识。'],
        ['数据管理', '上传 CSV/Excel 数据集，自动识别标签列，数据预览、样本统计、批量清空客户及相关记录。'],
        ['模型训练', '一次训练五个模型，输出七项评估指标、ROC 曲线、混淆矩阵与特征重要性，保存采样前后类别分布。'],
        ['模型详情', '按模型查看指标、混淆矩阵、ROC 曲线与特征贡献，旧记录缺字段时回退重算。'],
        ['风险预测', '单条预测与批量预测，输出违约概率与高/中/低三档风险等级。'],
        ['可解释性', 'SHAP 特征贡献度分析，量化各特征对单次预测的正向或负向影响。'],
        ['风险告警', '概率不低于 0.7 的高风险客户自动生成告警，支持待复核、已复核、已忽略闭环，单条删除与一键清空。'],
        ['可视化大屏', '样本与违约统计、五模型 AUC 对比、违约占比、特征重要性、模型雷达图等图表。'],
        ['报告导出', '一键导出包含五模型指标与数据统计的 Excel 评估报告。'],
        ['智能助手', '悬浮助手优先调用 DeepSeek 接口解答问题并引导跳转页面，无 Key 或网络异常时回退本地关键词兜底。'],
    ],
    col_widths=[3.2, 12.8])

h2('1.3 技术栈与版本')
add_table(
    ['层次', '技术与版本（requirements / package.json 实际锁定）'],
    [
        ['后端框架', 'Django 6.1，Django REST Framework 3.18.0，django-cors-headers 4.9.0'],
        ['数据处理', 'pandas 2.3.1，numpy 2.3.2，openpyxl 3.1.5'],
        ['机器学习', 'scikit-learn 1.9.0，scipy 1.18.0，xgboost 3.4.1，lightgbm 4.7.0，imbalanced-learn 0.14.2，joblib 1.5.3'],
        ['可解释性', 'shap 0.52.0'],
        ['前端', 'Vue 3，Vite 4，Vue Router 4，Element Plus 2，Axios 1，ECharts 5'],
        ['数据库', 'SQLite（本地免安装，基于 ORM，可迁移 MySQL/PostgreSQL）'],
        ['部署相关', 'uvicorn 0.52.3（可选，本地 runserver 调试不使用）'],
    ],
    col_widths=[3.2, 12.8])

# ============ 第2章 启动流程 ============
h1('二、环境准备与完整启动流程', page_break=True)

h2('2.1 环境要求')
bullet('Python 3.10 及以上，开发机实际使用 3.13；后端虚拟环境位于 backend\\.venv。')
bullet('Node.js 16 及以上，开发机实际使用 22；随 Node 安装 npm。')
bullet('操作系统为 Windows；后端端口 8000，前端开发端口 5173。')

h2('2.2 后端启动步骤')
body('在项目 backend 目录下，使用项目虚拟环境的 Python 解释器执行以下步骤。首次运行需要创建虚拟环境、安装依赖、迁移数据库；已完成的步骤可跳过。')
bullet('（1）进入后端目录：cd backend')
bullet('（2）创建并激活虚拟环境（已创建可跳过）：python -m venv .venv，再执行 .venv\\Scripts\\activate')
bullet('（3）安装后端依赖：python -m pip install -r requirements.txt；国内网络慢可追加 -i https://pypi.tuna.tsinghua.edu.cn/simple')
bullet('（4）生成并执行数据库迁移：python manage.py makemigrations，python manage.py migrate')
bullet('（5）启动后端服务：python manage.py runserver 0.0.0.0:8000')
body('看到 “Starting development server at http://0.0.0.0:8000/” 即表示后端启动成功。修改视图、路由或模型后，需要重启 runserver 才能生效。')

h2('2.3 前端启动步骤')
body('新开一个终端窗口（后端保持运行），进入 frontend 目录：')
bullet('（1）安装前端依赖：npm install；若报 ERESOLVE 依赖冲突，改用 npm install --legacy-peer-deps')
bullet('（2）启动前端开发服务：npm run serve')
body('前端通过 Axios 以 http://localhost:8000/api/ 为基础地址访问后端接口；报告导出为直连 URL，不经过 Axios 实例。')

h2('2.4 登录账号与访问地址')
add_table(
    ['项目', '内容'],
    [
        ['前端访问地址', 'http://localhost:5173'],
        ['后端接口地址', 'http://localhost:8000/api/'],
        ['演示账号一', 'admin / admin123'],
        ['演示账号二', 'localhost / 123456'],
        ['账号角色', '两个账号在数据库中的 role 字段均为 viewer（只读），密码校验实测通过'],
    ],
    col_widths=[3.6, 12.4])

h2('2.5 端到端使用流程')
body('登录系统后按以下顺序操作：进入数据管理上传数据集并预览统计；进入模型训练等待五模型训练完成；在大屏与模型详情页查看指标、混淆矩阵、ROC 与特征重要性；进入风险预测做单条或批量预测，查看风险分档与 SHAP 贡献；高风险记录自动进入告警中心，在告警中心完成复核、忽略或删除；最后可导出 Excel 评估报告。')

# ============ 第3章 项目结构与逐文件详解 ============
h1('三、项目结构与逐文件详解', page_break=True)

h2('3.1 目录结构')
add_table(
    ['路径', '说明'],
    [
        ['backend/credit_risk/', 'Django 工程配置：settings.py、urls.py、wsgi.py 等'],
        ['backend/riskapp/models.py', '6 张数据表定义'],
        ['backend/riskapp/urls.py', '21 条应用路由'],
        ['backend/riskapp/views.py', 'REST 视图，对接前端各功能接口'],
        ['backend/riskapp/ml_service.py', '机器学习核心：预处理、特征工程、划分、SMOTE、训练评估、推理、SHAP'],
        ['backend/riskapp/assistant_service.py', '智能助手服务层：DeepSeek 优先、本地兜底'],
        ['backend/riskapp/ai_config.py', '助手接口配置（Key、地址、模型、超时），已加入 .gitignore'],
        ['backend/models/', '训练落盘的模型文件（.joblib）、标准化器与特征列清单'],
        ['backend/upload_datasets/', '上传的数据集，含 UCI 信用卡违约数据集'],
        ['frontend/src/views/', '8 个页面组件'],
        ['frontend/src/components/', '悬浮智能助手组件'],
        ['frontend/src/api/index.js', 'Axios 接口封装（20 个调用 + 1 个直连导出地址）'],
        ['frontend/src/router/index.js', '路由表与登录守卫'],
        ['frontend/src/App.vue', '侧边栏布局与告警角标'],
    ],
    col_widths=[5.6, 10.4])

h2('3.2 工程配置 settings.py')
body('配置要点：数据库使用 SQLite（db.sqlite3）；DRF 权限配置为 AllowAny，未配置服务端认证类；CORS 允许所有来源，CSRF 受信来源包含前端 5173 端口；时区为 Asia/Shanghai；模型目录 MODEL_DIR 指向 backend/models；自定义用户模型为 riskapp.AdminUser；DEBUG 为 True（原型开发模式）。')
body('需要注意：接口层当前未做服务端鉴权，角色仅作为用户表字段保留；这是原型阶段的已知边界，生产环境需要补充会话或 Token 鉴权与接口级权限控制。')

h2('3.3 数据模型（6 张表）')
add_table(
    ['数据表', '主要字段与说明'],
    [
        ['AdminUser', '继承 AbstractUser；phone；role 取值 admin（管理员）、auditor（风控审核）、viewer（只读），默认 viewer；重定义 groups 与 user_permissions 以避免与原生 User 冲突。'],
        ['CreditCustomer', 'customer_id 唯一索引；LIMIT_BAL、SEX、EDUCATION、MARRIAGE、AGE；features_json（原始特征字典）；label（真实标签）；predicted_label、predicted_proba、predicted_at 为历史保留字段，当前无写入入口；created_at。'],
        ['TrainingLog', 'created_at；dataset_name；models_metrics（五模型指标）；models_params（参数与 SMOTE 比例）；features（特征列清单）；confusion_matrices；roc_curves；notes。'],
        ['PredictHistory', 'created_at；input_features；predicted_label；predicted_proba；model_name。单条与批量预测结果入库。'],
        ['FeatureWeight', 'model_name；computed_at；weights（特征权重字典）。'],
        ['RiskAlert', 'customer_id；input_features；predicted_proba；model_name；status（pending 待复核 / reviewed 已复核 / ignored 已忽略）；reviewed_at；review_note；created_at。'],
    ],
    col_widths=[3.0, 13.0])

h2('3.4 路由清单（21 条接口）')
add_table(
    ['方法', '路径', '视图', '职责'],
    [
        ['POST', 'auth/login/', 'LoginView', '账号密码校验，返回用户名、角色与本地标识令牌'],
        ['POST', 'auth/logout/', 'LogoutView', '退出登录'],
        ['GET', 'auth/user/', 'UserInfoView', '当前用户信息（原型返回未认证标识）'],
        ['POST', 'upload/', 'FileUploadView', '解析 CSV/Excel，识别标签列，批量入库（每批 500 条）'],
        ['GET', 'preview/', 'DataPreviewView', '按条数返回数据预览与总数'],
        ['DELETE', 'delete-all/', 'DeleteAllDataView', '清空客户数据及训练、预测、权重记录'],
        ['GET', 'stats/', 'DataStatsView', '返回总数、违约数、正常数与最近上传时间'],
        ['POST', 'train/', 'TrainModelsView', '组装数据、预处理、划分、SMOTE、训练五模型并落库'],
        ['GET', 'training-history/', 'TrainingHistoryView', '返回最近 20 次训练记录与最优模型'],
        ['GET', 'predict/sample/', 'SampleCustomerView', '随机返回一条真实客户记录供演示，可按标签筛选'],
        ['POST', 'predict/', 'PredictView', '单条预测、三档分级、写预测历史，高风险自动建告警'],
        ['POST', 'batch-predict/', 'BatchPredictView', '批量文件预测，统计三档数量，批量建告警（上限 500 条）'],
        ['GET', 'model-detail/<model_name>/', 'ModelDetailView', '返回模型指标、混淆矩阵、ROC 与特征列'],
        ['POST', 'shap/', 'SHAPView', '计算单客户特征 SHAP 贡献，取前 15 项'],
        ['GET', 'dashboard/', 'DashboardDataView', '返回大屏所需指标、特征重要性与类别分布'],
        ['GET', 'export-report/', 'ExportReportView', 'openpyxl 生成并下载 Excel 评估报告'],
        ['GET', 'alerts/', 'AlertListView', '告警列表，支持状态筛选与分页，返回待复核计数'],
        ['DELETE', 'alerts/clear/', 'AlertClearView', '按状态或全部清空告警'],
        ['POST', 'alerts/<id>/review/', 'AlertReviewView', '标记告警为已复核或已忽略，填写备注'],
        ['DELETE', 'alerts/<id>/delete/', 'AlertDeleteView', '删除单条告警'],
        ['POST', 'chat/', 'ChatAssistantView', '调用智能助手，返回回答、目标路由与来源标识'],
    ],
    col_widths=[1.6, 4.6, 3.0, 6.8], font_size=8.5)

h2('3.5 机器学习服务 ml_service.py')
body('该类是系统建模与推理的核心，主要环节如下。')
h2('3.5.1 预处理与特征工程')
bullet('缺失值：数值列用中位数填充，非数值列填 0；标签列、ID 列与含 default、payment 关键词的列不进入特征。')
bullet('派生特征（10 个）：UTIL_CUR、UTIL_MEAN、UTIL_MAX、PAY_RATIO、PAY_RATIO_1、STAT_MEAN、STAT_MAX、STAT_TREND、BILL_TREND、PAY_TOTAL。')
bullet('原始 23 个字段加 10 个派生特征，共 33 维；最后用 StandardScaler 标准化。字段不全时派生步骤原样返回，保证兼容。')
h2('3.5.2 划分与不平衡处理')
bullet('数据划分：train_test_split，test_size=0.2，random_state=42，按标签分层抽样；测试集保持真实分布。')
bullet('SMOTE 过采样：仅作用于训练集，sampling_strategy=0.5，random_state=42；先划分后采样，避免测试集信息泄漏。')
bullet('类别权重：按训练集负样本数与正样本数之比计算 scale_pos_weight，用于代价敏感学习；上线配置 spw=2.0。')
h2('3.5.3 五个模型与评估指标')
bullet('逻辑回归 LR；支持向量机 SVM（probability=False）；随机森林 RF；LightGBM；XGBoost。')
bullet('XGBoost 参数：n_estimators=300，max_depth=4，learning_rate=0.05，subsample=0.8，colsample_bytree=0.8，scale_pos_weight 取类别权重。')
bullet('七项指标：accuracy（准确率）、precision（精确率）、recall（召回率）、f1、auc（ROC 面积）、pr_auc（平均精确率 / PR-AUC）、ks（区分度最大值）。')
bullet('SVM 未开启概率输出时，用 decision_function 经 sigmoid（Platt 缩放）映射到 [0,1] 作为概率。')
h2('3.5.4 模型落盘与推理复用')
bullet('训练完成后各模型以 .joblib 存入 models 目录，并保存标准化器 scaler_latest.joblib 与特征列清单 feature_cols_latest.json。')
bullet('for_inference 类方法加载冻结的标准化器与特征列，推理时先做派生特征、对齐特征列，再用同一 scaler 标准化，保证训练与预处理口径一致。')
h2('3.5.5 SHAP 解释')
bullet('树模型使用 TreeExplainer；非树模型使用 KernelExplainer（背景样本 50 条，nsamples=100）。')
bullet('三维返回数组取违约类（第 2 列）贡献值，按绝对值排序取前 15 项返回前端。')

h2('3.6 视图层 views.py 关键逻辑')
bullet('登录：按用户名查询 AdminUser，check_password 校验通过后返回角色与本地标识令牌；不通过返回 400。')
bullet('上传：按扩展名读取 CSV 或 Excel，标签列在列名含 default、payment 的候选中取第一个；逐条构造客户对象，bulk_create 每批 500 条。')
bullet('训练：遍历客户记录组装 DataFrame，调用 MLService 完成预处理、划分、SMOTE 与训练；同步计算五模型 ROC 与混淆矩阵，写入 TrainingLog，并保存 XGBoost 特征权重到 FeatureWeight。')
bullet('单条预测：for_inference 加载模型与标准化器，predict_single 得到标签与概率；概率不低于 0.7 为高风险，0.3 至 0.7 为中风险，低于 0.3 为低风险；写 PredictHistory，高风险写 RiskAlert。')
bullet('批量预测：逐行调用 predict_single 统计三档数量，高风险告警批量入库，单次最多保留前 500 条。')
bullet('模型详情：优先使用训练时统一口径保存的混淆矩阵与 ROC；旧记录缺字段时，回退到 2000 条样本重新划分计算。')
bullet('导出报告：openpyxl 生成工作簿，写入训练时间、数据集、五模型指标与样本统计，返回 xlsx 下载流。')

h2('3.7 智能助手服务')
body('assistant_service.py 优先调用 DeepSeek 的 OpenAI 兼容接口，使用标准库 urllib 请求，不引入额外依赖；统一返回 {answer, target_route, source} 结构。当缺少 API Key、网络异常或返回解析失败时，自动回退本地关键词规则匹配，保证离线可用。ai_config.py 保存接口 Key、基础地址、模型名与超时时间，该文件已加入 .gitignore，不在文档与代码交付中暴露具体 Key。')

h2('3.8 前端结构')
h2('3.8.1 路由与守卫')
add_table(
    ['路由路径', '组件', '页面职责'],
    [
        ['/login', 'Login.vue', '登录页（public，不守卫）'],
        ['/', 'Dashboard.vue', '仪表盘：统计卡片、AUC 对比、违约占比、特征重要性、雷达图'],
        ['/upload', 'Upload.vue', '数据管理：上传、预览、样本统计、清空'],
        ['/train', 'Train.vue', '模型训练：参数配置、五模型指标表、采样前后分布对比'],
        ['/predict', 'Predict.vue', '风险预测：单条/批量预测、风险等级、SHAP 分析'],
        ['/alerts', 'Alert.vue', '告警中心：状态筛选、分页、复核/忽略、单条删除、一键清空'],
        ['/history', 'TrainingHistory.vue', '训练历史：历次记录对比与模型详情入口'],
        ['/model/:model_name', 'ModelDetail.vue', '模型详情：指标、混淆矩阵、ROC、特征重要性'],
    ],
    col_widths=[3.4, 3.6, 9.0])
body('路由守卫在 beforeEach 中检查 localStorage 的 auth_token，非公开路由无标识时跳转 /login。App.vue 提供侧边栏布局与告警角标；components/ChatAssistant.vue 为可拖动悬浮助手。')
h2('3.8.2 接口封装 api/index.js')
body('Axios 实例 baseURL 为 http://localhost:8000/api/，超时 600000 毫秒；文件上传使用 FormData 并设置 multipart 类型。除 20 个 Axios 调用外，报告导出通过 getExportReportUrl 返回直连 URL，由浏览器直接下载。')

# ============ 第4章 实验数据与结果口径 ============
h1('四、实验数据与结果口径（落盘数据）', page_break=True)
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
    col_widths=[2.4, 1.9, 1.9, 1.9, 1.7, 1.9, 2.0, 1.7], font_size=9)
body('XGBoost 在召回率、F1、AUC、PR-AUC、KS 五项上为五模型最高；准确率与精确率不是最高，原因与选型理由见第六部分答辩问答。')

h2('4.3 XGBoost 混淆矩阵（0.5 决策阈值）')
add_table(
    ['', '预测正常', '预测违约'],
    [
        ['实际正常', 'TN = 3922', 'FP = 751'],
        ['实际违约', 'FN = 566', 'TP = 761'],
    ],
    col_widths=[3.2, 6.4, 6.4])
body('该混淆矩阵对应 0.5 阈值下的分类结果；风险分级展示使用 0.7 与 0.3 两档阈值，口径不同，论文中不得混用。')

h2('4.4 三档风险分级结果（高危线 0.7，中风险下限 0.3）')
add_table(
    ['风险档位', '客户数', '其中违约', '说明'],
    [
        ['高风险（≥0.7）', '733', '492', '高风险档精确率 67.12%，自动生成告警'],
        ['中风险（0.3–0.7）', '2583', '600', '转人工复核'],
        ['低风险（<0.3）', '2684', '235', '通过低风险档仍有 235 条违约被漏判'],
    ],
    col_widths=[3.6, 2.4, 2.4, 7.6])
bullet('违约覆盖率（召回口径）：82.29%；漏判 235 条。')
bullet('需处置客户（高风险 + 中风险）共 3316 条，占测试集 55.27%。')

h2('4.5 特征重要性 TOP10（XGBoost）')
add_table(
    ['排名', '特征', '权重'],
    [
        ['1', 'STAT_MAX', '0.2228'],
        ['2', 'PAY_0', '0.1032'],
        ['3', 'STAT_MEAN', '0.0654'],
        ['4', 'EDUCATION', '0.0568'],
        ['5', 'PAY_5', '0.0331'],
        ['6', 'PAY_6', '0.0310'],
        ['7', 'PAY_TOTAL', '0.0308'],
        ['8', 'LIMIT_BAL', '0.0289'],
        ['9', 'MARRIAGE', '0.0280'],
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
body('继续下调阈值可以进一步降低漏判，但需人工复核的客户比例快速上升；0.20 阈值下漏判可降到 96 条，却要处置 75.12% 的客户，业务上不可行。上线阈值在召回与复核工作量之间取折中。')

h2('4.8 无采样对照（33 维，代价敏感 + 调参）')
add_table(
    ['配置', '覆盖率(0.3)', '漏判', '高风险告警', '说明'],
    [
        ['无采样，代价敏感 + 调参', '0.8711', '171', '932', '漏判略少，但告警量更大、精确率更低'],
        ['上线配置：SMOTE 0.5 + 类别权重 + 调参', '0.8229', '235', '733', '告警规模更可控，保留 SMOTE 流程项'],
    ],
    col_widths=[5.0, 2.4, 2.0, 2.4, 4.2], font_size=8.5)

# ============ 第5章 不平衡结论 ============
h1('五、类别不平衡问题的结论口径', page_break=True)

h2('5.1 实际采取的措施')
bullet('先按标签分层划分训练集与测试集，再仅对训练集做 SMOTE 过采样，测试集保持真实分布。')
bullet('按负正样本之比设置 XGBoost 的 scale_pos_weight，做代价敏感学习。')
bullet('构造 10 个派生特征，补充额度利用率、还款比例、状态趋势等信息。')
bullet('以召回率、AUC、PR-AUC、KS 等对不平衡更敏感的指标评估，不只看准确率。')

h2('5.2 缓解到什么程度')
body('相对基线，违约客户识别覆盖率由 57.27% 提升到 82.29%，漏判由 567 条降到 235 条；XGBoost 召回率 0.5735、PR-AUC 0.5626、KS 0.4250，在五模型中处于首位。但问题并未根治：0.5 阈值下仍有 566 条违约漏判、751 条正常客户被误判；0.3 分级口径下仍有 235 条违约落在低风险档。论文与答辩中统一表述为“显著缓解、未根治”，不使用“完全解决”“零漏判”等说法。')

h2('5.3 为什么无法在本数据集上根治')
body('可从两层理解。一是数据天花板：现有特征中正常客户与违约客户存在重叠，缺少收入、负债、征信记录、历史行为流水等强判别变量，标签本身也可能存在噪声；多组对照实验都无法把漏判压到接近零，说明仅凭现有字段存在识别上限。二是业务折中：阈值扫描显示，单纯压低阈值可以把覆盖率提高到 92.77%、漏判降到 96 条，但需要复核 75.12% 的客户，复核成本不可接受；风险模型本身是在漏判与误报之间做权衡。')

h2('5.4 与开题报告承诺的一致性')
body('开题与中期报告承诺的研究内容是“处理类别不平衡、规范采样与验证流程、提升少数类识别效果”，并未承诺彻底消除不平衡或做到零漏判。对照承诺逐项落地如下：')
add_table(
    ['开题承诺', '落地情况'],
    [
        ['针对不平衡构建 XGBoost 建模并调参', '已实现：类别权重自适应 + 网格/固定参数调参，XGBoost 召回、PR-AUC、KS 为五模型第一'],
        ['完成数据预处理与特征工程', '已实现：缺失值填充、33 维特征构造、标准化'],
        ['规范采样验证流程', '已实现：先分层划分后 SMOTE，仅训练集采样，测试集保持真实分布'],
        ['规范采样与模型评估', '已实现：七项指标评估，留存五模型对照、混淆矩阵、ROC、特征重要性'],
    ],
    col_widths=[5.6, 10.4])

# ============ 第6章 答辩问答 ============
h1('六、答辩高频问答与参考口径', page_break=True)

def qa(q, a_list):
    h2(q)
    for a in a_list:
        body(a)

qa('6.1 为什么 XGBoost 的准确率在五个模型里最低？', [
    '在类别不平衡数据下，准确率会被占多数的正常客户拉高：只要模型倾向于判正常，整体准确率就不低，但会漏掉违约客户。本系统给 XGBoost 设置了类别权重，决策边界向少数类（违约）倾斜，会把一部分正常客户误判为违约，因此误报增多，整体准确率被拉低。',
    '风控场景更看重违约客户能不能被识别出来，应主要看召回率、AUC、PR-AUC、KS 等指标。XGBoost 的召回率 0.5735、F1 0.5361、AUC 0.7785、PR-AUC 0.5626、KS 0.4250，均为五模型第一。',
    '代价是精确率偏低（0.5033），即预警名单里有一部分是误报。系统定位是辅助预警、供人工复核，不是自动拒贷，因此优先控制漏判、接受一定误报是合理的业务选择。',
])

qa('6.2 类别不平衡问题解决了吗？', [
    '结论是显著缓解、未根治。相对基线，违约覆盖率由 57.27% 提升到 82.29%，漏判由 567 条降到 235 条；但 0.5 阈值下仍有 566 条违约漏判、751 条误报，0.3 分级口径下仍有 235 条违约落在低风险档。',
    '提升来自 33 维特征工程、类别权重自适应和参数调参的叠加，SMOTE 是按中期承诺保留在流程中的采样项。不能表述为“完全解决不平衡”。',
])

qa('6.3 是不是这个数据集就只能做到这个程度，无法根本解决？', [
    '可以分两层回答。数据层面：现有字段之间特征重叠明显，缺少收入、负债、征信、行为流水等强变量，标签也可能有噪声，多组对照实验都无法把漏判压到接近零，说明在现有数据条件下存在识别上限。',
    '业务层面：阈值扫描证明，继续下调阈值可以把覆盖率提到 92.77%、漏判降到 96 条，但要复核 75.12% 的客户，业务不可行。模型本质是在漏判和误报之间权衡，不是单纯靠换模型就能消除。',
])

qa('6.4 你的方案和开题报告一致吗？', [
    '一致。开题和中期承诺的是处理不平衡、规范采样验证流程、提升少数类识别，没有承诺彻底解决或零漏判。四项承诺——XGBoost 不平衡建模与调参、预处理与特征工程、先划分后采样、规范采样与评估——都已在系统中落地，见 5.4 对照表。',
])

qa('6.5 LightGBM 准确率和精确率更高，为什么最终选 XGBoost？', [
    'LightGBM 准确率 0.8173、精确率 0.6351 更高，但召回率只有 0.4092，意味着更多违约客户被漏掉；XGBoost 召回率 0.5735，在风控最关键的漏判控制上更优。本课题目标是降低违约漏判、辅助预警，因此选召回与排序能力更符合业务目标的 XGBoost；其 AUC、PR-AUC、KS 同样为五模型第一，且与 SHAP 工具链结合更成熟。',
])

qa('6.6 AUC、召回率、精确率、F1、PR-AUC、KS 分别是什么？', [
    '准确率：整体判断正确的样本占比，不平衡时容易被多数类拉高。精确率：被预警为违约的客户中真正违约的比例。召回率：所有真正违约客户中被识别出来的比例，风控中最关注少漏判。F1：精确率与召回率的调和平均。AUC：ROC 曲线下面积，衡量整体区分能力，0.5 为随机、1 为完美。PR-AUC：精确率-召回率曲线下面积，类别不平衡时比 ROC-AUC 更敏感。KS：真正例率与假正例率的最大差值，衡量模型最大区分度。',
])

qa('6.7 一条客户数据从输入到出结果的完整流程？', [
    '前端录入或抽样载入特征，POST 到预测接口；后端通过 for_inference 加载冻结的标准化器与特征列，先做派生特征、对齐特征列、标准化，再用加载的模型输出违约概率；按 0.7、0.3 分档，写入预测历史；概率不低于 0.7 的自动生成告警；结果返回前端展示，必要时调用 SHAP 给出特征贡献。',
])

qa('6.8 高/中/低三档阈值是怎么定的？', [
    '结合业务经验设定：概率不低于 0.7 判高风险并自动告警，0.3 到 0.7 为中风险转人工复核，低于 0.3 为低风险。阈值不是模型输出的唯一标准，4.7 的阈值扫描说明阈值在召回与复核工作量之间折中；原型中阈值可在预测页面调整。',
])

qa('6.9 SHAP 是什么，为什么用它？', [
    'SHAP 基于博弈论 Shapley 值，把单次预测结果分解到每个特征上，量化各特征对结果的正向或负向贡献。它缓解了复杂模型的“黑箱”问题，让风控决策可解释、可审计。树模型用 TreeExplainer，非树模型用 KernelExplainer，最终取贡献绝对值前 15 项。',
])

qa('6.10 前后端怎么交互，跨域怎么解决？', [
    '前端用 Axios 以 JSON 调用后端 REST 接口，后端用 django-cors-headers 配置跨域允许；前后端通过接口契约解耦，可独立开发部署。报告导出为浏览器直连 URL 下载，不走 Axios 实例。',
])

qa('6.11 为什么用 SQLite 而不是 MySQL？', [
    '系统定位是单机原型验证，数据量约三万条，SQLite 零配置、便于演示和复现。数据访问基于 Django ORM，迁移到 MySQL 或 PostgreSQL 只需修改数据库配置并重新迁移，业务代码不需要改动。',
])

qa('6.12 系统还有哪些不足，后续怎么改进？', [
    '原型阶段的不足：接口层未做服务端鉴权，角色仅存标识；特征以现有字段为主，缺少收入、负债、征信、行为流水等强变量；没有模型在线更新与监控机制；SQLite 不适合高并发。后续可补充接口鉴权与权限、接入更多风险变量、增加模型更新与效果监控、引入分箱与交叉特征，并尝试深度学习模型与更多可解释性方法。',
])

# ============ 第7章 已知边界 ============
h1('七、已知边界与后续改进', page_break=True)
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

# ============ 第8章 常见问题排查 ============
h1('八、常见问题排查', page_break=True)
add_table(
    ['现象', '原因与处理'],
    [
        ['后端启动报 No module named', '未使用项目虚拟环境：进入 backend，确认 .venv 已激活，用项目解释器执行 python -m pip install -r requirements.txt'],
        ['前端安装依赖报 ERESOLVE', '执行 npm install --legacy-peer-deps 解决对等依赖冲突'],
        ['前端访问接口跨域失败', '确认后端 settings 中 CORS 配置允许来源，前端 baseURL 指向 http://localhost:8000/api/，后端处于运行状态'],
        ['页面时间比北京时间晚 8 小时', 'Django 存储 UTC 时间，视图已用 timezone.localtime 转换，settings 时区为 Asia/Shanghai；确认未手工改动时区设置'],
        ['SVM 预测概率异常', 'SVM 未开概率输出，代码用 decision_function 经 sigmoid 映射为概率，属正常处理'],
        ['训练后提示无标准化参数', '需先完成一次训练，落盘 scaler_latest.joblib 与特征列清单后再做推理'],
        ['出现 AUC 等于 1.0 的异常结果', '多为标签泄漏：代码已自动排除含 default/payment 的标签列与 ID 列；自定义数据集时确保标签列名包含上述关键词'],
        ['修改视图或路由后不生效', 'Django 开发服务需重启 runserver；前端改动由 Vite 热更新，必要时重启 npm run serve'],
        ['需要重置数据库', '删除 db.sqlite3，删除 migrations 目录下除 __init__.py 外的文件，再依次 makemigrations、migrate，重建登录账号'],
    ],
    col_widths=[4.6, 11.4], font_size=9)

# ============ 附录 截图清单 ============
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
        ['01', '系统总体架构图'],
        ['02', '系统功能模块结构图'],
        ['03', '数据库 ER 图'],
        ['04', '模型训练流程图'],
        ['05', '风险预测与预警流程图'],
        ['06', '系统用例图'],
    ],
    col_widths=[2.0, 10.0])

doc.save(OUT)
print('saved:', OUT)
