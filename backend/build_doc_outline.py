# -*- coding: utf-8 -*-
"""生成《毕设论文大纲》Word：河池学院理工科格式，按范文密度精简章节。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r'C:\Users\22121\Desktop\CreditRiskSystem'
OUT = os.path.join(ROOT, '毕设论文大纲-基于XGBoost的银行信贷风险评估与可视化预警系统.docx')

BLACK = RGBColor(0, 0, 0)
doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)
sec.header_distance = Cm(1.8)
sec.footer_distance = Cm(1.4)
sec.different_first_page_header_footer = True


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


def setup_heading(name, cn, size, before, after, bold=True):
    st = doc.styles[name]
    st.font.name = 'Times New Roman'
    st.font.size = Pt(size)
    st.font.bold = bold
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


def h1(t):
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def body(t, indent=True):
    p = doc.add_paragraph()
    if not indent:
        p.paragraph_format.first_line_indent = Pt(0)
    set_run(p.add_run(t), '宋体', 12)
    return p


def bpara(t):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    set_run(p.add_run(t), '黑体', 12)
    return p


def point(tag, t):
    p = doc.add_paragraph()
    set_run(p.add_run('【' + tag + '】'), '黑体', 12)
    set_run(p.add_run(t), '宋体', 12)
    return p


def center(t, cn='黑体', size=18, bold=False, before=0, after=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    set_run(p.add_run(t), cn, size, bold)
    return p


def caption(t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    set_run(p.add_run(t), '黑体', 10.5)
    return p


def add_table(headers, rows, col_widths=None, font_size=10.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, x in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        set_run(p.add_run(x), '黑体', font_size)
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:fill'), 'F2F2F2')
        c._tc.get_or_add_tcPr().append(shd)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))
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
            elif str(v).replace('.', '').replace('%', '').replace('-', '').isdigit():
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_run(p.add_run(str(v)), '宋体', font_size)
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    if col_widths:
        for r in t.rows:
            for i, w in enumerate(col_widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def add_field(paragraph, code, placeholder):
    run = paragraph.add_run()
    f1 = OxmlElement('w:fldChar')
    f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = code
    f2 = OxmlElement('w:fldChar')
    f2.set(qn('w:fldCharType'), 'separate')
    tt = OxmlElement('w:t')
    tt.text = placeholder
    f3 = OxmlElement('w:fldChar')
    f3.set(qn('w:fldCharType'), 'end')
    for e in (f1, it, f2, tt, f3):
        run._r.append(e)
    set_run(run, '宋体', 10.5)


hdr = sec.header.paragraphs[0]
hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
hdr.paragraph_format.first_line_indent = Pt(0)
set_run(hdr.add_run('河池学院2027届本科毕业论文（设计）'), '宋体', 10.5)

ftr = sec.footer.paragraphs[0]
ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
ftr.paragraph_format.first_line_indent = Pt(0)
add_field(ftr, 'PAGE', '1')

# ==================== 封面 ====================
body('', indent=False)
center('河池学院', '黑体', 22, True, 40, 30)
center('本科毕业论文（设计）大纲', '黑体', 16, True, 0, 60)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_before = Pt(20)
set_run(p.add_run('题    目：'), '黑体', 14)
set_run(p.add_run('基于XGBoost的银行信贷风险评估'), '宋体', 14)
p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.paragraph_format.first_line_indent = Pt(0)
set_run(p2.add_run('与可视化预警系统设计与实现'), '宋体', 14)

body('', indent=False)
for k, v in [('学    院：', '大数据与计算机学院'), ('专    业：', '数据科学与大数据技术'),
             ('学    号：', '2023102282'), ('学生姓名：', '杨  航'), ('指导教师：', '尹兰兰（讲师）')]:
    q = doc.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.first_line_indent = Pt(0)
    q.paragraph_format.space_before = Pt(6)
    set_run(q.add_run(k), '黑体', 14)
    set_run(q.add_run(v), '宋体', 14)

body('', indent=False)
center('二〇二六年  月', '宋体', 14, False, 60, 0)
doc.add_page_break()

# ==================== 使用说明 ====================
h1('使用说明')
body('本大纲依据开题报告、河池学院2026版理工科论文格式模板、往届同专业范例论文编制。设七章、二级标题27个、不设三级标题，与范例论文的章节密度相当。正文建议10000至12000字。每节括注两项：【要点】说明写什么；【图表】说明插哪张图哪个表。全文图12个、表7个，编号按出现顺序连续编排。')
body('范例论文为纯算法研究（绪论、理论、实验、总结四章）；本课题是系统设计与实现，须按学校工科规范增加需求分析、总体设计两章，故为七章。写作时先写第3章至第6章主体，最后写摘要与结论；文档已插入自动目录域，打开后全选按 F9 即按实际页码生成目录。')
caption('河池学院理工科毕业论文主要格式要求')
add_table(['项目', '格式要求'], [
    ['页面', 'A4 纵向；页边距上下左右均 2.5cm，装订线 0'],
    ['页眉页脚', '页眉五号宋体居中，内容为“河池学院2027届本科毕业论文（设计）”；页脚居中设页码'],
    ['论文题目', '黑体小二，居中'],
    ['摘要与关键词', '“摘要”二字四号黑体、其间空 1 格；内容小四楷体；关键词用分号分隔'],
    ['英文摘要', '题目 Times New Roman 三号加粗居中；“Abstract：”四号加粗；内容小四，行距固定 20 磅'],
    ['一级标题', '黑体四号，左对齐'],
    ['二级标题', '黑体小四，左对齐'],
    ['正文', '宋体小四，行距固定 25 磅，首行缩进 2 字符'],
    ['图题', '五号黑体，居中置于图下，句末无标点；图内文字小五宋体'],
    ['表题', '五号黑体，居中置于表上，句末无标点；表内容小五宋体'],
    ['参考文献', '标题黑体小四顶格；中文条目宋体五号、外文 Times New Roman 五号，行距固定 20 磅，按 GB/T 7714-2015 著录'],
    ['致谢', '标题黑体四号居中，内容宋体小四'],
], [3.0, 12.5])
doc.add_page_break()

# ==================== 目录 ====================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(0)
p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
p.paragraph_format.line_spacing = Pt(25)
set_run(p.add_run('目'), '黑体', 16)
set_run(p.add_run('    '), '黑体', 16)
set_run(p.add_run('录'), '黑体', 16)
toc_p = doc.add_paragraph()
toc_p.paragraph_format.first_line_indent = Pt(0)
toc_p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
toc_p.paragraph_format.line_spacing = Pt(20)
add_field(toc_p, 'TOC \\o "1-3" \\h \\z \\u', '（请按 Ctrl+A 后按 F9 更新目录）')
doc.add_page_break()

# ==================== 前置部分 ====================
h1('论文题目与前置部分')
point('题目', '基于XGBoost的银行信贷风险评估与可视化预警系统设计与实现，与开题报告一致。')
point('摘要', '约400字，按目的、方法、结果、结论四段：先写信贷违约识别的现实问题；再写以公开信用卡数据为对象、对比五类模型并优化XGBoost、以SMOTE处理不平衡、结合SHAP解释与概率分档预警；随后给出关键指标数值；最后指出系统形态与实用价值。不出现图表与文献编号。')
point('关键词', '建议6个：信贷风险评估；XGBoost；类别不平衡；SHAP；风险预警；可视化系统。')
point('英文部分', '英文题目、Abstract、Key words 置于参考文献之后、致谢之前，与中文字段逐项对应。')

# ==================== 1 绪论 ====================
h1('1  绪论')
point('字数', '约1200字。')
h2('1.1  研究背景与研究意义')
point('要点', '三层递进：信贷业务规模扩大带来客户量大、特征维度多的审核压力；人工审核与线性评分卡在复杂特征关系上受限；违约样本占比低使模型偏多数类、易漏判。意义分理论与应用：补齐“算法—解释—预警—系统”链条的工程实践，为中小银行提供轻量可运行方案。')
h2('1.2  国内外研究现状')
point('要点', '分国外、国内两部分，各自用非编号小标题“国外研究现状”“国内研究现状”，与范例论文写法一致。国外按方法演进顺序，引用可解释集成CRISP-DM流程、信用评分系统综述、MK-SMOTE与M-SMOTE、农村数字信贷评分、银行风险管理综述，归纳为以算法验证与综述为主、工程实践有限。国内按“不平衡处理、模型改进、可解释性、系统实现”四类归纳，每类取1至2篇代表。末尾用一段评述指出三点局限：指标偏重总体准确率、解释与预警多为分离研究、可运行系统缺乏，由此引出本课题。')
h2('1.3  研究内容与论文结构')
point('要点', '列四条研究内容：数据预处理与特征工程；五模型统一口径对比与XGBoost优化；SHAP解释与分档预警闭环；系统实现与测试。再用一段话说明七章逻辑关系，不复述标题。')

# ==================== 2 理论与技术 ====================
h1('2  相关理论与技术基础')
point('字数', '约1200字。只写与系统实现直接相关的原理。')
h2('2.1  信贷风险评估与XGBoost算法原理')
point('要点', '先界定信用风险与违约，说明本课题以数据集标签字段表示下月是否违约、任务为二分类，并简述信用评分由专家判断、统计评分卡到机器学习的三阶段演进。再由Boosting串行加法模型说明“后一棵树拟合前者的残差”，给出目标函数为损失项加正则项、正则项对树复杂度的约束，解释二阶泰勒展开、列抽样与缺失值自动方向，并交代学习率、最大深度等关键参数的作用方向。公式居中并编（1）（2）。')
h2('2.2  类别不平衡处理与SHAP解释')
point('要点', '两段：先说明不平衡使模型偏多数类、准确率失真，再讲SMOTE在少数类近邻间插值合成样本，明确“只在训练集采样、测试集保持真实分布”的原则；再说明Shapley值把一次预测的偏离分解到各特征、正负方向可读，树模型可用TreeExplainer高效计算。')
h2('2.3  系统开发技术栈')
point('要点', '三块各二至三句：Django REST Framework的分层与序列化、Vue3的组件化与响应式状态、ECharts在指标对比与曲线类图表的适配；另用两句说明OpenAI兼容接口与结构化JSON输出的必要性。只写选型理由，不写密钥细节。')

# ==================== 3 需求分析 ====================
h1('3  系统需求分析')
point('字数', '约1500字。')
h2('3.1  可行性分析')
point('要点', '技术、经济、运行三方面各一段：数据公开可用且无缺失、算法有成熟开源实现、技术栈可完成训练与部署；全部采用开源组件与单机部署、无需商业授权与服务器采购；浏览器访问、免安装客户端，贴合审核人员操作习惯。')
h2('3.2  功能需求分析')
point('要点', '按管理员与风控审核员两类角色描述需求，再汇总为八项功能清单。')
caption('表1  系统功能需求清单')
add_table(['编号', '功能模块', '需求描述'], [
    ['F1', '用户与登录', '账号密码登录，区分角色，保持与退出登录状态'],
    ['F2', '数据管理', '上传CSV或Excel，分页预览，统计样本与正负样本数，支持清空'],
    ['F3', '模型训练', '配置测试集与采样比例，训练五类模型，输出七项指标并保存记录'],
    ['F4', '模型评估', '查看指标、混淆矩阵与ROC曲线，横向对比，识别最佳模型'],
    ['F5', '在线预测', '单条录入输出违约概率与风险等级，支持批量预测与结果导出'],
    ['F6', '分级预警', '按概率三档，高风险自动告警，支持复核与忽略，形成闭环'],
    ['F7', '可视化展示', '仪表盘聚合关键指标与分布，支持导出报表'],
    ['F8', '智能助手', '通用问答与页面导航，提供离线兜底，降低使用门槛'],
], [2.0, 3.2, 10.3])
h2('3.3  非功能需求分析')
point('要点', '分性能、安全、可用性三类，每类给出可验证表述：单条预测响应迅速、批量预测允许较长耗时；敏感字段脱敏、密钥不进前端；单模块异常不影响整体且助手有离线兜底。不写无法度量的空泛目标。')
h2('3.4  系统用例与业务流程分析')
point('要点', '画管理员与风控审核员两名参与者的用例图并说明各用例触发与结果；再用一段描述“上传—训练—预测—分档—告警—复核”主流程的输入与输出。')
point('图表', '图1 系统用例图（06-系统用例图.png）。')

# ==================== 4 总体设计 ====================
h1('4  系统总体设计')
point('字数', '约1800字。')
h2('4.1  设计目标与总体架构')
point('要点', '先提出四项原则及落点：算法与业务解耦、前后端分离、评估口径统一可复现、关键功能可解释可追溯。再说明三层B/S结构：表现层负责界面与图表渲染，业务接口层负责请求编排与算法调度，数据模型层负责持久化与模型文件管理；前后端以REST传JSON，跨域由CORS统一放行。')
point('图表', '图2 系统总体架构图（01-系统总体架构图.png）。')
h2('4.2  功能模块设计')
point('要点', '按职责而非页面数量划分七个模块：数据管理、训练与评估、风险预测、分级预警、可视化、智能助手、系统管理，并标出模块间依赖方向。')
point('图表', '图3 系统功能模块结构图（02-系统功能模块结构图.png）。')
h2('4.3  数据库设计')
point('要点', '先画E-R图说明六个实体与联系基数，再用表列字段、类型、约束，重点交代JSON字段用途（原始特征行、指标、参数、混淆矩阵与ROC）；说明索引加在客户编号等高频字段。末尾正面交代逻辑外键取舍：未建物理外键，因特征以JSON存半结构化形态、表间主要为流程关系、逻辑外键便于反复导入重训，一致性由业务层保证。此为答辩常见追问点。')
point('图表', '图4 数据库E-R图（03-数据库ER图.png）。')
caption('表2  数据表清单')
add_table(['表名', '用途', '关键字段'], [
    ['AdminUser', '管理员账号与角色', 'username、role、phone'],
    ['CreditCustomer', '客户原始特征与标签', 'customer_id、features_json、label'],
    ['TrainingLog', '训练记录与评估结果', 'models_metrics、confusion_matrices、roc_curves'],
    ['PredictHistory', '预测留痕', '输入特征、预测标签、违约概率、模型名'],
    ['FeatureWeight', '各模型特征权重', 'model_name、weights'],
    ['RiskAlert', '高风险告警与复核', 'predicted_proba、status、review_note'],
], [4.0, 5.0, 6.5])
h2('4.4  核心流程与接口设计')
point('要点', '训练流程按“取数—预处理—划分—采样—训练—评估—落库—保存模型”八步，标注“先划分后采样”的位置与原因；预测流程分单条与批量两条路径，说明三档判断（不低于0.7高风险、0.3至0.7中风险、低于0.3低风险）与告警生成。接口按模块分组列方法与路径，说明统一JSON返回、错误以状态码区分，完整清单置于附录A。')
point('图表', '图5 模型训练流程图（04-模型训练流程图.png）；图6 风险预测与预警流程图（05-风险预测与预警流程图.png）。')
caption('表3  主要接口设计')
add_table(['模块', '方法', '路径', '用途'], [
    ['认证', 'POST', '/api/auth/login/', '登录校验并返回角色'],
    ['数据', 'POST', '/api/upload/', '上传数据集并入库'],
    ['训练', 'POST', '/api/train/', '执行五模型训练与评估'],
    ['评估', 'GET', '/api/model-detail/<模型名>/', '返回指标、混淆矩阵与ROC'],
    ['预测', 'POST', '/api/predict/', '单条预测并分档'],
    ['预警', 'DELETE', '/api/alerts/<编号>/delete/', '删除单条告警'],
    ['助手', 'POST', '/api/chat/', '智能问答与页面导航'],
], [2.2, 2.2, 6.5, 4.6], font_size=10)
h2('4.5  安全与密钥管理设计')
point('要点', '说明登录态由前端令牌维持、开发期接口放行策略及上线前需收紧；第三方模型密钥仅存后端配置文件并纳入版本忽略清单，前端不接触密钥。')

# ==================== 5 详细实现 ====================
h1('5  系统详细实现')
point('字数', '约2500字，本章为全文重点。')
h2('5.1  开发环境与工程结构')
point('要点', '列出语言、框架版本与关键依赖；后端按配置目录、业务应用、模型目录组织，前端按接口层、路由层、视图层、组件层组织，给出不超过三层的工程结构树。数据管理部分写上传解析、标签列自动识别、批量入库事务与清空逻辑，重点说明识别规则如何避免把标签当特征。')
point('图表', '图7 系统登录与数据上传界面（组合图：登录页.png、数据上传.png）。')
h2('5.2  模型训练与评估实现')
point('要点', '交代固定参数：测试集占比20%、随机种子42、五模型共用同一测试集；说明先划分后采样的必要性，若先采样会让合成样本泄漏进测试集、指标虚高，早期指标异常即由此定位。给出采样前后类别数对比：采样前正常18691、违约5309，采样后正常18691、违约9345，说明SMOTE只作用于训练集。再说明七项指标口径、无概率模型以决策函数映射为概率，强调指标与混淆矩阵同源、同一次训练。最后交代模型持久化：带时间戳存文件、训练记录入库可追溯、按模型名加载。')
point('图表', '图8 SMOTE采样前后训练集类别分布对比（SMOTE 采样前后训练集类别分布对比.png）。')
h2('5.3  风险预测与分级预警实现')
point('要点', '写清单条预测的特征对齐、缺失补零、复用训练期标准化参数并说明为何必须复用；批量预测的逐行处理与统计；告警生成规则、复核状态流转与备注留存，以及单条删除与一键删除的处理。')
point('图表', '图9 单条预测结果与告警列表（组合图：单条高风险客户.png、单条低风险客户.png、高风险客户预警列表.png）。')
h2('5.4  可解释、可视化与智能助手实现')
point('要点', '可解释部分说明树模型用TreeExplainer、非树模型用KernelExplainer的选型依据，输出按贡献绝对值排序并区分正负方向，前端以条形图呈现。可视化部分说明仪表盘聚合的五类图表与报表导出字段。助手部分说明其定位为辅助增强、不参与核心预测链路，结构化输出答案与路由并约束路由白名单，断网或密钥失效时退回本地关键词规则兜底。')
point('图表', '图10 可视化仪表盘与智能助手（组合图：仪表盘1.png、仪表盘2.png、助手对话截图）。')
h2('5.5  前端界面实现')
point('要点', '说明布局与导航、各功能页面的组织方式，图表组件挂载时初始化、离开时释放以免内存泄漏。不逐页复述界面元素。')

# ==================== 6 测试验证 ====================
h1('6  系统测试与验证')
point('字数', '约1800字。')
h2('6.1  测试环境与测试方案')
point('要点', '列出软硬件与依赖版本：Windows 10或11、Python 3.11 虚拟环境、Node.js 22、Django REST Framework、Vue3与Vite、SQLite、30000条23特征的公开信用卡数据集。说明采用功能测试、性能测试、模型验证三类方法，模型验证以同一测试集6000条指标为准。')
h2('6.2  功能测试')
point('要点', '按模块列用例，每条含编号、测试项、预期与实际结果，覆盖上传、训练、预测、告警复核与删除、助手问答与导航。')
caption('表4  功能测试用例（节选）')
add_table(['编号', '测试项', '预期结果'], [
    ['T01', '登录与身份校验', '正确账号进入首页，错误账号提示失败'],
    ['T02', '数据集上传', '解析成功并显示样本与正负样本数'],
    ['T03', '模型训练', '五模型训练完成，返回七项指标并生成记录'],
    ['T04', '模型详情查看', '指标、混淆矩阵与ROC一致，矩阵四格合计6000'],
    ['T05', '单条预测', '返回违约概率并按三档给出风险等级'],
    ['T06', '高风险自动告警', '概率不低于0.7时生成告警并可复核'],
    ['T07', '告警删除', '单条与一键删除均生效且统计同步更新'],
    ['T08', '智能助手导航', '提问训练相关问题时跳转到训练页'],
    ['T09', '离线兜底', '断网时仍能回答操作问题并导航'],
], [2.0, 4.5, 9.0])
h2('6.3  模型性能验证')
point('要点', '给出五模型七项指标对比表并逐项分析，说明以AUC为主要选型依据同时兼顾精确率与召回率；再对比采样前后召回率与KS变化，说明SMOTE对少数类识别的提升及精确率的相应牺牲，据此说明预警场景召回优先于准确率。图与表之后进入一致性验证。')
caption('表5  五模型性能指标对比（本系统实测，测试集6000条）')
add_table(['模型', '准确率', '精确率', '召回率', 'F1', 'AUC', 'PR-AUC', 'KS'], [
    ['逻辑回归', '81.00%', '60.52%', '40.54%', '48.56%', '0.7097', '0.4939', '0.3628'],
    ['支持向量机', '80.78%', '58.86%', '43.56%', '50.06%', '0.7298', '0.4995', '0.3847'],
    ['随机森林', '80.83%', '59.74%', '40.92%', '48.57%', '0.7537', '0.5315', '0.3936'],
    ['LightGBM', '81.55%', '62.85%', '40.54%', '49.29%', '0.7692', '0.5508', '0.4112'],
    ['XGBoost', '81.43%', '62.51%', '40.09%', '48.85%', '0.7589', '0.5260', '0.4030'],
], [2.5, 1.8, 1.8, 1.8, 1.7, 1.6, 1.9, 1.9], font_size=9)
point('图表', '图11 五模型指标对比与ROC曲线（组合图：五模型指标对比图.png、ROC曲线.png）。')
point('要点', '接着说明早期版本因取数与标准化口径不一致，出现过混淆矩阵样本数与测试集不符、反算召回率与指标表冲突；修复后矩阵与指标在同一次训练中算好并落库。给出修复后数据并做一致性反算，再解释特征重要性前十位的业务含义：还款状态贡献最大、额度与教育程度次之、账期序列存在近期效应。')
caption('表6  混淆矩阵与指标一致性验证（XGBoost）')
add_table(['项目', '数值', '反算结果'], [
    ['真负例 TN', '4354', '—'],
    ['假正例 FP', '319', '—'],
    ['假负例 FN', '795', '—'],
    ['真正例 TP', '532', '—'],
    ['样本合计', '6000', '与测试集规模一致'],
    ['召回率', '40.09%', '532/(532+795)'],
    ['精确率', '62.51%', '532/(532+319)'],
    ['准确率', '81.43%', '(4354+532)/6000'],
], [4.0, 3.5, 8.0])
body('说明：本表与表5同属一次训练的同一口径。重训后数值会小幅波动，但矩阵合计恒为6000，反算结果与指标表始终一致。', indent=True)
point('图表', '图12 混淆矩阵与特征重要性前十位（组合图：混淆矩阵（XGBoost）.png、特征重要性TOP10（XGBoost）.png）。')
h2('6.4  系统性能与测试结论')
point('要点', '记录单条与批量预测响应时间，说明训练耗时主要来自支持向量机与网格搜索；交代连续操作与异常输入下的稳定性；最后逐项对应需求给出结论：功能需求全部实现并通过用例、模型指标可用且口径一致、演示环境下运行稳定。不写只“测试通过”而无依据的结论。')

# ==================== 7 总结 ====================
h1('7  总结与展望')
point('字数', '约800字。')
h2('7.1  工作总结')
point('要点', '按四条研究内容收束，写清完成了什么、得到什么结果、解决了什么问题，与1.3节呼应，不重复摘要原句。')
h2('7.2  主要创新点')
point('要点', '四点，每点写“做了什么、相比已有做法改进了什么”：统一口径且先划分后采样的多模型对比框架，混淆矩阵与指标同源落库以解决评估一致性；SHAP解释与概率分档串联为“预测—分档—告警—复核”闭环；以逻辑外键加业务层保证一致性的轻量数据结构，支撑反复导入重训；引入大模型智能助手承担问答与导航。')
h2('7.3  不足与展望')
point('要点', '如实写三点不足：数据库为单机文件型不适合高并发；特征工程仍以原始字段为主、未做分箱与交叉特征；模型未实现在线更新。各配一句改进方向。并说明选型：LightGBM的AUC略高约0.01，但XGBoost在精确率、解释工具链成熟度与工业部署案例上更均衡，故作主模型、LightGBM作对比基线。')

# ==================== 后置部分 ====================
h1('参考文献')
point('要点', '沿用开题报告已核实的15篇文献（外文5篇、中文10篇），按正文首次引用顺序编号，按 GB/T 7714-2015 著录：中文条目用全角标点，外文用半角并留空格；正文以上标标注序号。不增补未实际阅读的文献。')

h1('附录A  主要接口清单')
point('要点', '完整列出后端全部接口的方法、路径、参数与返回字段，控制在一至两页，以系统实际实现为准。')

h1('附录B  运行与部署说明')
point('要点', '给出后端与前端启动命令、依赖安装步骤、数据集放置路径与常见问题排查，命令须与实际环境一致。')

h1('致谢')
point('要点', '感谢指导教师对选题、算法调试与论文修改的指导，感谢学院与实验室提供的条件，感谢同学在测试中的帮助。语言庄重平实，约300字。')

doc.add_page_break()

# ==================== 图表清单 ====================
h1('附：图表与素材对照清单')
body('下表把已有素材与章节位置一一对应，写作时照此插入，不必重复绘图。图12个、表7个。', indent=True)
caption('表7  图表与素材对照清单')
add_table(['编号', '名称', '章节', '对应素材'], [
    ['图1', '系统用例图', '3.4', '06-系统用例图.png'],
    ['图2', '系统总体架构图', '4.1', '01-系统总体架构图.png'],
    ['图3', '系统功能模块结构图', '4.2', '02-系统功能模块结构图.png'],
    ['图4', '数据库E-R图', '4.3', '03-数据库ER图.png'],
    ['图5', '模型训练流程图', '4.4', '04-模型训练流程图.png'],
    ['图6', '风险预测与预警流程图', '4.4', '05-风险预测与预警流程图.png'],
    ['图7', '登录与数据上传界面', '5.1', '登录页.png、数据上传.png'],
    ['图8', 'SMOTE采样前后类别分布', '5.2', 'SMOTE 采样前后训练集类别分布对比.png'],
    ['图9', '单条预测结果与告警列表', '5.3', '单条高风险客户.png、单条低风险客户.png、高风险客户预警列表.png'],
    ['图10', '可视化仪表盘与智能助手', '5.4', '仪表盘1.png、仪表盘2.png、助手截图'],
    ['图11', '五模型指标对比与ROC曲线', '6.3', '五模型指标对比图.png、ROC曲线.png'],
    ['图12', '混淆矩阵与特征重要性前十位', '6.3', '混淆矩阵（XGBoost）.png、特征重要性TOP10（XGBoost）.png'],
    ['表1', '系统功能需求清单', '3.2', '大纲自建'],
    ['表2', '数据表清单', '4.3', '大纲自建'],
    ['表3', '主要接口设计', '4.4', '大纲自建'],
    ['表4', '功能测试用例（节选）', '6.2', '大纲自建'],
    ['表5', '五模型性能指标对比', '6.3', '系统实测'],
    ['表6', '混淆矩阵与指标一致性验证', '6.3', '系统实测'],
    ['表7', '图表与素材对照清单', '附', '本文档'],
], [1.6, 5.5, 2.0, 6.4], font_size=9.5)
body('界面截图保持原始宽高比、宽度不超过版心；组合图按(a)(b)(c)标注子图并在图题中说明。训练页、训练历史、混淆矩阵与特征重要性等截图可分别补入5.2、5.4与6.3节，但不与上述图重复表达同一信息。', indent=True)

doc.save(OUT)
print('saved:', OUT)
print('paragraphs:', len(doc.paragraphs))
print('tables:', len(doc.tables))
print('headings:', sum(1 for p in doc.paragraphs if p.style.name.startswith('Heading')))
