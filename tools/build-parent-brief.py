# -*- coding: utf-8 -*-
"""生成「Python 课程内容说明（家长版）」docx。

内容取自 output/Python课程/Python课程教学大纲.md（家长已修订版）：
15 个模块的知识点与典型题目，改写为家长可读的语言，不出现课时、上课时间。
"""
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "output", "Python课程", "Python课程内容说明-家长版.docx")

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x75, 0xB6)
GRAY = RGBColor(0x59, 0x59, 0x59)
DARK = RGBColor(0x26, 0x26, 0x26)
LABEL = RGBColor(0x2E, 0x75, 0xB6)

FONT_TITLE = "微软雅黑"
FONT_HEAD = "微软雅黑"
FONT_BODY = "宋体"

PHASES = [
    ("第一阶段 · 让程序开口说话", "M01–M02", [
        ("01", "输出与第一行代码",
         "print 输出、字符串与引号、程序逐行执行、看懂第一类报错",
         "把文字和图形精确打印到屏幕上：Hello,World!、字符三角形、字符菱形"),
        ("02", "输入、变量与赋值",
         "input 读入、整数转换 int()、变量与赋值、一次读入多个数",
         "读入两个数完成加减乘：A+B 问题、A×B 问题、空格分隔输出"),
    ]),
    ("第二阶段 · 让程序学会计算与判断", "M03–M05", [
        ("03", "整数运算与数位",
         "整除 // 与取余 %、运算优先级、拆数位、字符与编码、布尔值就是 0 和 1",
         "带余除法、反向输出三位数、ASCII 码与字符互转、向上取整（苹果和虫子）"),
        ("04", "浮点数与格式化输出",
         "小数与整数相除、f-string 保留位数、场宽对齐、四舍五入的坑、math 里的 π 与开方",
         "温度换算、圆与球的计算、保留 3 位小数、海伦公式求面积、大象喝水"),
        ("05", "分支结构：让程序做选择",
         "if / elif / else、比较与逻辑运算 and / or / not、条件的先后顺序、边界情况",
         "判断正负与奇偶、闰年、分段函数与邮资、三角形判定、简单计算器、石头剪子布"),
    ]),
    ("第三阶段 · 让程序学会重复与存数据", "M06–M10", [
        ("06", "循环基础",
         "for 与 range、累加与计数、找最大值最小值、循环变量的作用范围",
         "求平均分、求和、找最高分、统计满足条件的数、鸡尾酒疗法"),
        ("07", "循环进阶：while、递推与模拟",
         "while 与「不知道要循环几次」、递推、用多个变量模拟过程状态",
         "角谷猜想、级数求和、斐波那契数列、球弹跳高度、津津的储蓄计划"),
        ("08", "枚举与数位处理",
         "枚举法（把所有可能试一遍）、用循环拆出每一位、枚举范围与判断条件、先估算次数",
         "数 1 的个数、含 k 个 3 的数、数字反转、不定方程、画矩形、金币"),
        ("09", "一维列表：把数据存起来",
         "列表与下标、两种遍历写法、append 与切片、排序、去重与计数",
         "陶陶摘苹果、白细胞计数、直方图、最长平台、开关灯、整数去重、校门外的树"),
        ("10", "二维列表：表格与矩阵",
         "列表的列表、matrix[i][j] 先行后列、双重循环读写、转置 / 旋转 / 边界 / 鞍点",
         "矩阵加法与转置、边缘元素之和、图像相似度与旋转、鞍点计算"),
    ]),
    ("第四阶段 · 让程序学会组织与抽象", "M11–M15", [
        ("11", "字符串处理",
         "字符串的索引与切片、find / count / replace / split / join、字符分类、按字符与按单词两种思路",
         "回文判断、密码翻译、单词替换与翻转、Vigenère 密码、统计单词数"),
        ("12", "函数：把逻辑装进盒子",
         "def 定义、参数与返回值、return 立即结束、把重复代码抽成函数",
         "三数最大值、短信计费、甲流初筛、用函数求 1+2+…+N"),
        ("13", "递归：函数调用自己",
         "递归出口与规模缩小、递归展开图、递归与循环的取舍、栈溢出",
         "数位求和、Ackermann 函数、Hermite 多项式、带参数的 f(x,n)"),
        ("14", "数论与进制",
         "素数判定（试除到平方根）、筛法、质因数分解、进制转换（除 k 取余、乘 k 累加）",
         "素数个数、完全数、质因数分解、素数对与回文素数、二进制分类、进制转换"),
        ("15", "排序与记录：一个小系统",
         "sorted 与 key、多关键字排序、把一条记录打包、稳定排序",
         "成绩排序、第 k 名、最高分学生、病人排队"),
    ]),
]

OUTCOMES = [
    ("读题", "读懂一段中文题面，把要求拆成「输入什么、怎么处理、输出什么」三步。"),
    ("写码", "写出结构清晰、能一次跑通的 Python 程序，而不是靠反复试错拼出来。"),
    ("验收", "程序通过在线评测的全部测试点，包括边界数据和较大规模的数据。"),
    ("迁移", "遇到同类新题，能自己判断该用循环、列表还是函数，而不是等老师给模板。"),
]

FAQ = [
    ("需要什么基础？",
     "会四则运算、认识英文字母大小写即可。课程从第一行代码讲起，不要求任何编程经验。"),
    ("题目会不会太难？",
     "每道题都标了难度和建议（精讲 / 必做 / 选做）。按顺序做，只有涉及新知识点的题才会安排精讲，"
     "明显超纲或重复的题会标为跳过。"),
    ("怎么判断孩子真的学会了？",
     "每个模块都有明确的过关标准，以题目能否通过评测为准，不靠印象打分。"
     "家长随时可以看到做题记录和通过情况。"),
    ("学完能到什么程度？",
     "掌握 Python 基础语法与常见算法套路，具备参加 CSP-J 等入门级编程活动的语法基础，"
     "也为后续学习数据结构与算法打下底子。"),
]


# ------------------------------------------------------------------ 工具函数
def set_font(run, name, size=None, bold=None, color=None, italic=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    return run


def para(doc_or_cell, text="", style=None, space_before=0, space_after=0,
         line=1.5, align=None, indent=None, first_line=None):
    p = doc_or_cell.add_paragraph(style=style) if hasattr(doc_or_cell, "add_paragraph") else doc_or_cell
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if indent is not None:
        pf.left_indent = Cm(indent)
    if first_line is not None:
        pf.first_line_indent = Cm(first_line)
    if text:
        set_font(p.add_run(text), FONT_BODY, 10.5, color=DARK)
    return p


def bottom_border(p, color="2E75B6", size=6, space=4):
    pPr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    pPr.append(borders)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def table_borders(table, color="D9D9D9"):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def cell_text(cell, text, size=9.5, bold=False, color=DARK, align=WD_ALIGN_PARAGRAPH.LEFT,
              name=FONT_BODY, line=1.35):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = line
    set_font(p.add_run(text), name, size, bold=bold, color=color)
    return p


def cell_lines(cell, lines, size=9, bold=False, color=DARK, align=WD_ALIGN_PARAGRAPH.LEFT,
               name=FONT_BODY, line=1.35):
    """一格多段：避免「枚举」这类词被从中间折行。"""
    cell.text = ""
    for i, text in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.alignment = align
        pf = p.paragraph_format
        pf.space_before = Pt(2 if i == 0 else 0)
        pf.space_after = Pt(0 if i < len(lines) - 1 else 2)
        pf.line_spacing = line
        set_font(p.add_run(text), name, size, bold=bold, color=color)
    return cell


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_font(run, FONT_BODY, 9, color=GRAY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


# ------------------------------------------------------------------ 文档
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2.4)
section.right_margin = Cm(2.4)

normal = doc.styles["Normal"]
normal.font.name = FONT_BODY
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)

add_page_number(section)

# ---- 标题区
p = para(doc, space_before=6, space_after=2, line=1.2)
set_font(p.add_run("Python 编程课程 · 内容说明"), FONT_TITLE, 22, bold=True, color=NAVY)

p = para(doc, space_after=10, line=1.3)
set_font(p.add_run("从写出第一行代码，到独立解决一类问题"), FONT_HEAD, 11.5, color=BLUE)
bottom_border(p, color="2E75B6", size=8)

# ---- 课程定位
p = para(doc, space_before=10, space_after=6, line=1.6, first_line=0)
p.paragraph_format.first_line_indent = Cm(0)
set_font(p.add_run(
    "这门课不是照着一本教材从头讲到尾，而是按「编程能力生长的顺序」重新组织知识点："
    "先让程序把结果说清楚，再让它会算、会判断、会重复，最后学会把数据存起来、把逻辑封装起来。"
    "题目全部来自洛谷公开题库《信息学奥赛一本通》，共 170 余道，按知识点重新归类，"
    "每讲完一个点就配一批难度递进的题当堂练——学一个点，就用它做几道题，而不是先学一学期理论再碰题。"),
    FONT_BODY, 10.5, color=DARK)

# ---- 课程地图
p = para(doc, space_before=12, space_after=4, line=1.2)
set_font(p.add_run("课程地图"), FONT_HEAD, 13, bold=True, color=NAVY)

table = doc.add_table(rows=1, cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
widths = [Cm(3.3), Cm(5.2), Cm(7.7)]
table_borders(table, "DCE6F1")

hdr = table.rows[0].cells
for i, (text, w) in enumerate(zip(["阶段", "核心能力", "对应模块"], widths)):
    hdr[i].width = w
    shade(hdr[i], "1F3864")
    cell_text(hdr[i], text, size=9.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
              align=WD_ALIGN_PARAGRAPH.CENTER, name=FONT_HEAD)

MAP_ROWS = [
    ("第一阶段", "会表达：把结果准确显示", ["M01 输出　M02 输入与变量"]),
    ("第二阶段", "会计算、会判断：分情况处理", ["M03 运算与数位　M04 小数与格式", "M05 分支"]),
    ("第三阶段", "会重复、会存数据：处理一批数据", ["M06 循环　M07 递推模拟", "M08 枚举　M09 列表　M10 二维表"]),
    ("第四阶段", "会组织、会抽象：代码开始有结构", ["M11 字符串　M12 函数　M13 递归", "M14 数论进制　M15 排序"]),
]
for idx, row in enumerate(MAP_ROWS):
    cells = table.add_row().cells
    for i, (value, w) in enumerate(zip(row, widths)):
        cells[i].width = w
        if idx % 2 == 1:
            shade(cells[i], "F2F7FC")
        if i == 2:
            cell_lines(cells[i], value, size=9, color=DARK)
        else:
            cell_text(cells[i], value, size=9, bold=(i == 0), color=DARK,
                      align=WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT)

# ---- 逐模块
p = para(doc, space_before=16, space_after=2, line=1.2)
set_font(p.add_run("每个模块学什么、做什么题"), FONT_HEAD, 13, bold=True, color=NAVY)
p = para(doc, space_after=2, line=1.4)
set_font(p.add_run("「学什么」是知识点，「做什么题」是当堂和课后要动手完成的题。"),
         FONT_BODY, 9.5, color=GRAY)

for phase_title, phase_range, modules in PHASES:
    p = para(doc, space_before=8, space_after=2, line=1.2)
    set_font(p.add_run(phase_title), FONT_HEAD, 11.5, bold=True, color=NAVY)
    set_font(p.add_run("　" + phase_range), FONT_HEAD, 9, color=GRAY)
    bottom_border(p, color="D9E2F3", size=6, space=2)
    p.paragraph_format.keep_with_next = True

    for num, name, know, tasks in modules:
        p = para(doc, space_before=4, space_after=0, line=1.2, indent=0.4)
        set_font(p.add_run(num + "　"), FONT_HEAD, 10.5, bold=True, color=BLUE)
        set_font(p.add_run(name), FONT_HEAD, 10.5, bold=True, color=DARK)
        p.paragraph_format.keep_with_next = True

        p = para(doc, space_before=0, space_after=0, line=1.3, indent=0.4)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.keep_with_next = True
        set_font(p.add_run("学什么　"), FONT_BODY, 10, bold=True, color=LABEL)
        set_font(p.add_run(know), FONT_BODY, 10, color=DARK)

        p = para(doc, space_before=0, space_after=0, line=1.3, indent=0.4)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        set_font(p.add_run("做什么　"), FONT_BODY, 10, bold=True, color=LABEL)
        set_font(p.add_run(tasks), FONT_BODY, 10, color=DARK)

# ---- 学完会怎样
p = para(doc, space_before=16, space_after=2, line=1.2)
set_font(p.add_run("学完之后，孩子能做到什么"), FONT_HEAD, 13, bold=True, color=NAVY)
p.paragraph_format.keep_with_next = True
p = para(doc, space_after=4, line=1.4)
set_font(p.add_run("衡量标准不是「学了几种语法」，而是下面四件事能不能独立完成。"),
         FONT_BODY, 9.5, color=GRAY)

for word, desc in OUTCOMES:
    p = para(doc, space_before=2, space_after=2, line=1.4)
    p.paragraph_format.left_indent = Cm(1.2)
    p.paragraph_format.first_line_indent = Cm(-1.2)
    set_font(p.add_run("● "), FONT_BODY, 10, color=BLUE)
    set_font(p.add_run(word + "　"), FONT_HEAD, 10.5, bold=True, color=NAVY)
    set_font(p.add_run(desc), FONT_BODY, 10.5, color=DARK)

# ---- 家长常问
p = para(doc, space_before=14, space_after=4, line=1.2)
set_font(p.add_run("家长常问"), FONT_HEAD, 13, bold=True, color=NAVY)
bottom_border(p, color="D9E2F3", size=6, space=3)
p.paragraph_format.keep_with_next = True

for q, a in FAQ:
    p = para(doc, space_before=6, space_after=1, line=1.3)
    set_font(p.add_run("Q　" + q), FONT_HEAD, 10.5, bold=True, color=NAVY)
    p.paragraph_format.keep_with_next = True
    p = para(doc, space_before=0, space_after=0, line=1.45)
    p.paragraph_format.left_indent = Cm(0.9)
    set_font(p.add_run("A　"), FONT_HEAD, 10, bold=True, color=BLUE)
    set_font(p.add_run(a), FONT_BODY, 10, color=DARK)

# ---- 结尾
p = para(doc, space_before=12, space_after=0, line=1.4)
set_font(p.add_run("课程中的每一道题都可以在洛谷在线题库中查到并提交评测，学习记录可随时回看。"),
         FONT_BODY, 9, color=GRAY)

# ---- 文档属性
doc.core_properties.title = "Python 编程课程内容说明（家长版）"
doc.core_properties.subject = "Python 入门课程 · 知识点与题目一览"
doc.core_properties.author = "Python 课程教研"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("saved:", OUT)

# ---- 自检
chk = Document(OUT)
texts = [p.text for p in chk.paragraphs if p.text.strip()]
print("paragraphs:", len(texts), "tables:", len(chk.tables))
joined = "\n".join(texts)
for mod in ("01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15"):
    assert any(t.startswith(mod + "　") for t in texts), mod
for bad in ("课时", "半小时", "每次课", "每周", "分钟"):
    assert bad not in joined, bad
assert "170 余道" in joined
assert len(chk.tables) == 1 and len(chk.tables[0].rows) == 5
print("checks ok")
