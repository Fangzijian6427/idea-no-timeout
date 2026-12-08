# -*- coding: utf-8 -*-
"""生成 Python 课程题单：知识点标注 + 教学排序（xlsx / md / txt）。

用法：python tools/build-python-course-plan.py
输出：output/Python课程/
"""

import os
import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python_course_data import CHAPTERS, MODULES  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "Python课程")

# 每个模块内的教学顺序（显式指定，比按难度自动排更贴近讲课节奏）
ORDER = {
    "M01": ["B2002", "B2005", "B2025"],
    "M02": ["B2003", "B2007", "B2033", "B2023"],
    "M03": ["B2008", "B2009", "B2010", "B2028", "B2034", "B2020", "B2017", "B2018", "B2019", "P5709"],
    "M04": ["B2024", "B2021", "B2022", "B2004", "B2011", "B2013", "B2014", "B2015", "B2027",
            "B2012", "B2080", "B2006", "B2016", "B2029", "B2030", "B2031", "B2149", "B2026"],
    "M05": ["B2035", "B2036", "B2037", "B2038", "B2039", "B2040", "B2049", "B2042", "B2044",
            "B2041", "B2043", "B2045", "B2047", "B2048", "B2050", "B2150", "B2051", "B2052",
            "B2112", "B2130", "B2046", "B2053"],
    "M06": ["B2054", "B2055", "B2056", "B2057", "P5724", "B2058", "B2059", "B2060", "B2061",
            "B2087", "B2062", "B2063", "B2065", "B2066", "B2067", "B2151"],
    "M07": ["B2077", "P1035", "P1085", "B2076", "B2064", "B2069", "B2070", "B2153", "B2079", "P1089"],
    "M08": ["B2152", "B2078", "B2154", "B2082", "B2068", "B2081", "B2071", "B2072", "P1307",
            "B2073", "B2074", "B2075", "B2083", "P2669", "B2086", "B2133"],
    "M09": ["P1046", "B2088", "B2089", "B2091", "B2090", "B2094", "B2095", "B2096", "B2097",
            "B2092", "P1047", "B2098", "P1003", "P1540", "B2087", "P5724"],
    "M10": ["B2099", "B2104", "B2101", "B2103", "B2106", "B2102", "B2100", "B2105", "B2107", "B2108"],
    "M11": ["B2109", "B2111", "B2110", "B2124", "B2113", "B2114", "B2155", "B2115", "B2117",
            "B2118", "B2135", "B2119", "B2120", "B2121", "B2122", "B2156", "B2126", "B2123",
            "P1125", "P1308", "P1079", "B2116"],
    "M12": ["B2129", "B2157", "B2131", "B2142"],
    "M13": ["B2145", "B2144", "B2146", "B2147", "B2148"],
    "M14": ["B2128", "B2127", "B2085", "B2084", "B2137", "B2132", "B2134", "B2138", "B2136",
            "B2139", "B2140", "B2143", "B2141"],
    "M15": ["B2158", "B2125", "B2159", "B2160"],
}

MODULE_NAME = {m[0]: m[1] for m in MODULES}

# ---------------------------------------------------------------- 数据整理
rows = []  # (chap_no, chap_title, chap_desc, seq, id, name, module, kp, py, stars, advice, teach, note)
for chap_no, (chap_title, chap_desc, items) in enumerate(CHAPTERS, start=1):
    for seq, it in enumerate(items, start=1):
        pid, name, module, kp, py, stars, advice, teach, note = it
        rows.append(dict(chap_no=chap_no, chap_title=chap_title, chap_desc=chap_desc, seq=seq,
                         id=pid, name=name, module=module, kp=kp, py=py, stars=stars,
                         advice=advice, teach=teach, note=note))

expected = {1: 5, 2: 30, 3: 20, 4: 43, 5: 46, 6: 27, 7: 5}
got = {}
for r in rows:
    got[r["chap_no"]] = got.get(r["chap_no"], 0) + 1
assert got == expected, f"章节题数不符: {got} != {expected}"

by_id = {}
for r in rows:
    by_id.setdefault(r["id"], []).append(r)

# 校验 ORDER 的模块与题号合法
assert sorted(ORDER) == [m[0] for m in MODULES], "ORDER 模块不全"
for mcode in [m[0] for m in MODULES]:
    ids = ORDER[mcode]
    assert len(ids) == len(set(ids)), f"{mcode} 内重复"
    for pid in ids:
        assert pid in by_id, f"{mcode} 中的 {pid} 不存在"
        assert any(x["module"] == mcode for x in by_id[pid]), f"{pid} 未标记为 {mcode}"

# 按 ORDER 生成排序后的行（id(x) 去重，避免字典重复引用同一行）
ordered = []
placed = set()
for mcode in [m[0] for m in MODULES]:
    for pid in ORDER[mcode]:
        for x in by_id[pid]:
            if x["module"] == mcode and id(x) not in placed:
                ordered.append(x)
                placed.add(id(x))
                break

# 未被 ORDER 引用的记录是重复题：插到同题号第一次出现的位置后面，标「跳过」
leftovers = [x for x in rows if id(x) not in placed]
for x in leftovers:
    pos = next((i for i, y in enumerate(ordered) if y["id"] == x["id"]), len(ordered) - 1)
    ordered.insert(pos + 1, x)
    placed.add(id(x))

assert len(ordered) == len(rows), f"排序后 {len(ordered)} != {len(rows)}"
assert len(placed) == len(rows), "有记录被重复放置"
assert all(x["advice"] == "跳过" for x in leftovers), \
    "未进入 ORDER 的记录只应是重复题（标「跳过」）"

total = len(rows)
uniq = len(by_id)
stat = {"精讲": 0, "必做": 0, "选做": 0, "跳过": 0}
for r in rows:
    stat[r["advice"]] += 1
module_count = {}
for r in ordered:
    module_count[r["module"]] = module_count.get(r["module"], 0) + 1

# ---------------------------------------------------------------- 样式常量
FONT_CN = "微软雅黑"
C_HEAD = "1F3864"
C_HEAD2 = "2F5597"
C_BAND = "EDF2FA"
C_ORANGE = "FCE4D6"
C_GREEN = "E2EFDA"
C_GRAY = "F2F2F2"
C_SKIP = "D9D9D9"
C_PHASE = ["DDEBF7", "E2EFDA", "FFF2CC", "FCE4D6"]

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

PHASE_OF_MODULE = {
    "M01": "① 起步：能输出", "M02": "① 起步：能输出", "M03": "② 算数：会计算", "M04": "② 算数：会计算",
    "M05": "③ 选择：会判断", "M06": "④ 重复：会循环", "M07": "④ 重复：会循环", "M08": "④ 重复：会循环",
    "M09": "⑤ 批量：会存数据", "M10": "⑤ 批量：会存数据", "M11": "⑥ 文本：会处理字符串",
    "M12": "⑦ 抽象：会封装", "M13": "⑦ 抽象：会封装", "M14": "⑧ 数学：会用数论", "M15": "⑨ 组织：会排序",
}
ADVICE_FILL = {"精讲": C_ORANGE, "必做": C_GREEN, "选做": C_GRAY, "跳过": C_SKIP}


def disp_len(text):
    """按半角单位估算显示宽度：中日韩字符算 2。"""
    return sum(2 if ord(ch) > 127 else 1 for ch in str(text))


def row_height(cells, min_h=22, max_h=110, line_h=15.5, pad=6):
    """cells: [(文本, 列宽), ...]，按最挤的一列估算需要的行高。"""
    lines = 1
    for text, width in cells:
        if text in (None, ""):
            continue
        capacity = max(4.0, width * 1.02)
        lines = max(lines, -(-disp_len(text) // capacity))
    return max(min_h, min(max_h, lines * line_h + pad))


def style_header(ws, row, ncols, height=26):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT_CN, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=C_HEAD)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = height


def write_table(ws, start_row, headers, widths):
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        ws.cell(row=start_row, column=i, value=h)
        ws.column_dimensions[get_column_letter(i)].width = w
    style_header(ws, start_row, len(headers))
    return start_row + 1


# ---------------------------------------------------------------- 工作簿
wb = Workbook()

# ---- Sheet 0 使用说明
ws = wb.active
ws.title = "使用说明"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 118

ws["B2"] = "Python 课程题单 · 知识点标注与教学排序"
ws["B2"].font = Font(name=FONT_CN, size=18, bold=True, color=C_HEAD)
ws.row_dimensions[2].height = 34

ws["B3"] = "数据来源：洛谷题单 401《信息学奥赛一本通》第 1~7 章（家长提供截图）　|　共 %d 条记录，去重后 %d 道题" % (total, uniq)
ws["B3"].font = Font(name=FONT_CN, size=10, color="595959")
ws.row_dimensions[3].height = 22

lines = [
    ("一、这张表解决什么问题", True),
    ("把 7 个题单里的每道题标上知识点，再按「Python 知识依赖」从低到高重排，形成一条可以直接照着讲课的顺序。"
     "原来的章节顺序是按 C++ 教材排的，对 Python 课来说有几处可以提前或后移（如分支、函数、字符串），重排后每个模块只讲一个主题。", False),
    ("", False),
    ("二、五个工作表怎么用", True),
    ("① 刷题顺序：主讲义。一行一道题，按 M01→M15 排好；「精讲」课上一起写，「必做」课后独立完成，「选做」学有余力，「跳过」是重复题。", False),
    ("② 按章节对照：家长对照洛谷题单勾进度时用，保留原章节顺序。", False),
    ("③ 课程大纲：15 个模块的课时、理论讲解要点、精讲例题、配套练习、过关标准。", False),
    ("④ 知识点阶梯：一页看清 15 个模块的能力跃迁与题量分布。", False),
    ("", False),
    ("三、怎么排课", True),
    ("1. 一次课 1.5 小时：理论 20 分钟 + 精讲例题 1~2 道（一起写、一起调错）+ 独立练习 2~3 道 + 讲评 15 分钟。", False),
    ("2. 一个模块不一定一次讲完。题量大的模块（M04 浮点、M05 分支、M11 字符串、M14 数论）按表中顺序拆成 2~3 次课。", False),
    ("3. 每次课只引入一个新语法点，其余时间用来把旧语法用熟；新语法第一次出现时用「精讲」题当场示范。", False),
    ("4. 重复题（B2080 / B2087 / P5724 / B2125 / B2131）只做一次，第二次出现时用来复习或直接跳过。", False),
    ("5. 每完成一个模块，用该模块最后 1~2 道「必做」题做小测，限时独立完成。", False),
    ("", False),
    ("四、列的含义", True),
    ("模块：M01~M15，见「课程大纲」；同一模块内的行就是讲课顺序。", False),
    ("知识点：这道题练什么（概念层）；Python 语法点：具体写到代码里是哪些写法（语法层）。", False),
    ("难度：1~5 星，按「读题难度 + 代码长度 + 边界情况」估的，不是洛谷难度分。", False),
    ("教学要点：这道题在课上要强调的那一句话，可直接当讲解提纲。", False),
    ("", False),
    ("五、两点提醒", True),
    ("1. 知识点是按题目标题和一本通原题归类的，个别题（如 B2041 收集瓶盖赢大奖、B2072 分苹果）请上课前看一眼题面，若与标注不符，按题面微调标签即可。", False),
    ("2. Python 与 C++ 的差异已在要点里标出（// 与 /、整数无溢出、f-string、pow 三参数等），讲课时可以顺带告诉孩子「C++ 里要写更多行」。", False),
]
r = 5
for text, is_head in lines:
    cell = ws.cell(row=r, column=2, value=text)
    if is_head:
        cell.font = Font(name=FONT_CN, size=11, bold=True, color=C_HEAD2)
        ws.row_dimensions[r].height = 26
    else:
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = row_height([(text, 118)], min_h=20)
    r += 1

# ---- Sheet 1 刷题顺序
ws = wb.create_sheet("刷题顺序")
headers = ["序号", "阶段", "模块", "题号", "题目", "知识点（概念）", "Python 语法点", "难度", "建议", "教学要点（课上强调这句）", "备注"]
widths = [6, 15, 6, 10, 34, 28, 22, 7, 7, 50, 14]
row_i = write_table(ws, 1, headers, widths)
ws.freeze_panes = "E2"

prev_module = None
module_seq = 0
for n, rec in enumerate(ordered, start=1):
    if rec["module"] != prev_module:
        module_seq += 1
        prev_module = rec["module"]
    band = C_BAND if module_seq % 2 == 1 else "FFFFFF"
    values = [n, PHASE_OF_MODULE[rec["module"]], rec["module"], rec["id"], rec["name"],
              rec["kp"], rec["py"], "★" * rec["stars"], rec["advice"], rec["teach"], rec["note"]]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=band)
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (2, 5, 6, 7, 10, 11),
                                   horizontal="center" if c in (1, 3, 4, 8, 9) else "left")
    ws.cell(row=row_i, column=4).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD2)
    ws.cell(row=row_i, column=8).font = Font(name="Segoe UI Symbol", size=9, color="C55A11")
    adv_cell = ws.cell(row=row_i, column=9)
    adv_cell.fill = PatternFill("solid", fgColor=ADVICE_FILL[rec["advice"]])
    adv_cell.font = Font(name=FONT_CN, size=10, bold=True,
                         color="808080" if rec["advice"] == "跳过" else "262626")
    if rec["advice"] == "跳过":
        for c in (4, 5, 6):
            ws.cell(row=row_i, column=c).font = Font(name=FONT_CN, size=10, color="808080",
                                                     strike=True)
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=26, max_h=96)
    row_i += 1

ws.auto_filter.ref = f"A1:K{row_i - 1}"
ws.print_title_rows = "1:1"
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True

# ---- Sheet 2 按章节对照
ws = wb.create_sheet("按章节对照")
headers = ["章节", "章内序号", "题号", "题目", "建议模块", "学习建议", "备注"]
widths = [16, 8, 10, 40, 9, 9, 18]
row_i = write_table(ws, 1, headers, widths)
ws.freeze_panes = "A2"

chap_order = []
for rec in rows:
    if rec["chap_no"] not in chap_order:
        chap_order.append(rec["chap_no"])
chap_fill = {}
for i, cn in enumerate(chap_order):
    chap_fill[cn] = C_PHASE[i % len(C_PHASE)]

for rec in rows:
    values = [rec["chap_title"], rec["seq"], rec["id"], rec["name"],
              rec["module"], rec["advice"], rec["note"]]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=chap_fill[rec["chap_no"]])
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (1, 4, 7),
                                   horizontal="center" if c in (1, 2, 3, 5, 6) else "left")
    ws.cell(row=row_i, column=3).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD2)
    adv = ws.cell(row=row_i, column=6)
    adv.fill = PatternFill("solid", fgColor=ADVICE_FILL[rec["advice"]])
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=22, max_h=60)
    row_i += 1

ws.auto_filter.ref = f"A1:G{row_i - 1}"
ws.print_title_rows = "1:1"
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True

# ---- Sheet 3 课程大纲
ws = wb.create_sheet("课程大纲")
headers = ["模块", "名称", "课时", "理论讲解要点", "精讲例题", "配套练习（必做/选做）", "过关标准"]
widths = [7, 16, 6, 58, 22, 52, 44]
row_i = write_table(ws, 1, headers, widths)
ws.freeze_panes = "A2"

for i, (mcode, mname, hours, theory, demo, practice, standard) in enumerate(MODULES):
    values = [mcode, mname, hours, theory, demo, practice, standard]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=C_BAND if i % 2 == 0 else "FFFFFF")
        cell.border = BORDER
        cell.alignment = Alignment(vertical="top", wrap_text=c in (2, 4, 5, 6, 7),
                                   horizontal="center" if c in (1, 3) else "left")
    ws.cell(row=row_i, column=1).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD2)
    ws.cell(row=row_i, column=2).font = Font(name=FONT_CN, size=10, bold=True)
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=60, max_h=140)
    row_i += 1

total_hours = sum(m[2] for m in MODULES)
ws.cell(row=row_i, column=1, value="合计").font = Font(name=FONT_CN, size=10, bold=True)
ws.cell(row=row_i, column=3, value=total_hours).font = Font(name=FONT_CN, size=10, bold=True)
ws.cell(row=row_i, column=2, value="按每次课 1.5 小时算，约 %d 次课" % round(total_hours / 1.5)).font = Font(
    name=FONT_CN, size=10, bold=True, color=C_HEAD)
for c in range(1, 8):
    ws.cell(row=row_i, column=c).fill = PatternFill("solid", fgColor="DDEBF7")
    ws.cell(row=row_i, column=c).border = BORDER
    ws.cell(row=row_i, column=c).alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[row_i].height = 26

ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True

# ---- Sheet 4 知识点阶梯
ws = wb.create_sheet("知识点阶梯")
headers = ["层级", "模块", "名称", "能力跃迁（学完能做到）", "题量", "对应原章节"]
widths = [8, 7, 20, 66, 8, 20]
row_i = write_table(ws, 1, headers, widths)

chap_of_module = {}
for rec in rows:
    chap_of_module.setdefault(rec["module"], [])
    if rec["chap_desc"] not in chap_of_module[rec["module"]]:
        chap_of_module[rec["module"]].append(rec["chap_desc"])

ability = {
    "M01": "能让计算机说一句话、画一个图形，看懂最基本的报错",
    "M02": "能从键盘读入数据，存进变量，再算出来输出",
    "M03": "能用 // 和 % 拆数位、处理整除与余数，理解字符就是数字",
    "M04": "能处理小数、控制输出格式、把数学公式翻译成代码",
    "M05": "能让程序根据不同情况走不同分支，不漏边界",
    "M06": "能让一段代码重复执行，完成求和、计数、找最值",
    "M07": "能写“做到满足条件为止”的循环，维护多个状态做模拟",
    "M08": "能系统枚举所有可能，能用循环拆解任意整数的每一位",
    "M09": "能先把一批数据存进列表，再统一处理（排序、去重、计数）",
    "M10": "能处理表格/图像这类二维数据，能推导下标变换",
    "M11": "能按字符和按单词两种粒度处理文本，会加密、编码、统计",
    "M12": "能把重复逻辑封装成函数，代码开始有结构",
    "M13": "能照着数学定义写递归，理解递归出口",
    "M14": "掌握素数、质因数、进制转换这些竞赛常驻工具",
    "M15": "能把多条记录按多个关键字排序输出，完成一个小型信息管理系统",
}

for i, (mcode, mname, hours, theory, demo, practice, standard) in enumerate(MODULES):
    values = ["L%02d" % (i + 1), mcode, mname, ability[mcode], module_count.get(mcode, 0),
              "、".join(chap_of_module[mcode])]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=C_BAND if i % 2 == 0 else "FFFFFF")
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (3, 4, 6),
                                   horizontal="center" if c in (1, 2, 5) else "left")
    ws.cell(row=row_i, column=2).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD2)
    ws.row_dimensions[row_i].height = 34
    row_i += 1

row_i += 1
ws.cell(row=row_i, column=1, value="统计").font = Font(name=FONT_CN, size=11, bold=True, color=C_HEAD)
row_i += 1
summary = [
    ("记录总数（含重复）", "%d 条" % total),
    ("不重复题目", "%d 道" % uniq),
    ("建议精讲", "%d 道" % stat["精讲"]),
    ("课后必做", "%d 道" % stat["必做"]),
    ("选做 / 挑战", "%d 道" % stat["选做"]),
    ("重复题（跳过）", "%d 条" % stat["跳过"]),
    ("总课时", "%.1f 课时（每次课 1.5 小时，约 %d 次课）" % (total_hours, round(total_hours / 1.5))),
]
for label, value in summary:
    ws.cell(row=row_i, column=1, value=label).font = Font(name=FONT_CN, size=10, bold=True, color="595959")
    ws.merge_cells(start_row=row_i, start_column=1, end_row=row_i, end_column=2)
    c = ws.cell(row=row_i, column=3, value=value)
    c.font = Font(name=FONT_CN, size=10, color="262626")
    ws.merge_cells(start_row=row_i, start_column=3, end_row=row_i, end_column=6)
    ws.row_dimensions[row_i].height = 20
    row_i += 1

ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True

xlsx_path = os.path.join(OUT_DIR, "Python题单-知识点标注与教学排序.xlsx")
wb.save(xlsx_path)

# ---------------------------------------------------------------- Markdown
md = []
md.append("# Python 课程题单：知识点标注与教学排序\n")
md.append("> 数据来源：洛谷题单 401《信息学奥赛一本通》第 1~7 章，共 %d 条记录、%d 道不重复题。  " % (total, uniq))
md.append("> 排序依据：Python 知识依赖（不是原章节顺序），同模块内由易到难。\n")
md.append("## 一、15 个模块总览\n")
md.append("| 层级 | 模块 | 名称 | 课时 | 题量 | 学完能做到 |")
md.append("|---|---|---|---|---|---|")
for i, (mcode, mname, hours, theory, demo, practice, standard) in enumerate(MODULES):
    md.append("| L%02d | %s | %s | %.1f | %d | %s |" % (i + 1, mcode, mname, hours,
                                                       module_count.get(mcode, 0), ability[mcode]))
md.append("")
md.append("合计 %.1f 课时，按每次课 1.5 小时约 %d 次课。\n" % (total_hours, round(total_hours / 1.5)))

md.append("## 二、逐模块：讲什么、做哪些题\n")
for i, (mcode, mname, hours, theory, demo, practice, standard) in enumerate(MODULES):
    md.append("### L%02d %s · %s（%.1f 课时，%d 题）\n" % (i + 1, mcode, mname, hours,
                                                       module_count.get(mcode, 0)))
    md.append("**理论讲解要点**：%s\n" % theory)
    md.append("**精讲例题**：%s（课上一起写、一起调错）\n" % demo)
    md.append("**过关标准**：%s\n" % standard)
    md.append("**题目顺序**：\n")
    md.append("| # | 题号 | 题目 | 知识点 | 难度 | 建议 |")
    md.append("|---|---|---|---|---|---|")
    k = 0
    for rec in ordered:
        if rec["module"] != mcode:
            continue
        k += 1
        md.append("| %d | %s | %s | %s | %s | %s |" % (
            k, rec["id"], rec["name"].replace("|", "/"), rec["kp"], "★" * rec["stars"], rec["advice"]))
    md.append("")

md.append("## 三、重复题与跳过清单\n")
md.append("| 题号 | 题目 | 保留在 | 重复出现在 | 处理 |")
md.append("|---|---|---|---|---|")
md.append("| B2080 | 计算多项式的值 | 第二章 · M04 浮点数 | 第四章 | 只做一次 |")
md.append("| B2087 | 与指定数字相同的数的个数 | 第四章 · M06 循环 | 第五章 | 只做一次 |")
md.append("| P5724 | 求极差 | 第四章 · M06 循环 | 第五章 | 只做一次 |")
md.append("| B2125 | 最高分数的学生姓名 | 第五章 · M15 排序 | 第七章 | 只做一次 |")
md.append("| B2131 | 甲流病人初筛 | 第六章 · M12 函数 | 第七章 | 只做一次 |")
md.append("")
md.append("## 四、排课建议\n")
md.append("1. **一次课 1.5 小时**：理论 20 分钟 + 精讲 1~2 道（一起写、一起调错）+ 独立练习 2~3 道 + 讲评 15 分钟。")
md.append("2. **一个模块可以拆几次课**：M04 浮点、M05 分支、M11 字符串、M14 数论题量大，按表中顺序拆成 2~3 次。")
md.append("3. **一次只引入一个新语法**，其余时间用旧语法做题；新语法第一次出现时用「精讲」题当场示范。")
md.append("4. **重复题当复习**：第二次出现的重复题可以用来检查遗忘，不必重讲。")
md.append("5. **模块收尾做小测**：用该模块最后 1~2 道「必做」题限时独立完成。")
md.append("6. **提前/后移的题**：B2112 石头剪子布、B2130 简单算术表达式求值本质是分支，已提前到 M05；P1085 不高兴的津津本质是循环最值，已提前到 M07；P1540 机器翻译本质是列表，已并入 M09。")
md.append("")
md.append("## 五、Python 与 C++ 的差异提醒\n")
md.append("- `/` 一定得到浮点数，整除要用 `//`；`%` 对负数的结果与 C++ 不同。")
md.append("- 整数不会溢出，`A*B` 这类题不需要 `long long`。")
md.append("- 输出用 f-string（`f\"{x:.3f}\"`），比 `printf` 更直观。")
md.append("- `pow(a, b, m)` 三参数直接做快速幂取模，B2075 幂的末尾可以一行解决。")
md.append("- 字符串的切片 `s[::-1]` 一行完成反转，B2124 回文判断可以一行写完。")
md.append("- 讲课时可以顺带说「这个在 C++ 里要写十几行」，让孩子知道自己学的是更省事的工具。")
md.append("")

md_path = os.path.join(OUT_DIR, "Python课程教学大纲.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md))

# ---------------------------------------------------------------- 纯题号
txt_path = os.path.join(OUT_DIR, "刷题顺序-纯题号.txt")
ids = [rec["id"] for rec in ordered if rec["advice"] != "跳过"]
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(ids) + "\n")

print("OK")
print("xlsx:", xlsx_path)
print("md  :", md_path)
print("txt :", txt_path)
print("records=%d uniq=%d hours=%.1f" % (total, uniq, total_hours))
print("advice:", stat)
print("module_count:", module_count)
