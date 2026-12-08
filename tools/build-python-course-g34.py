# -*- coding: utf-8 -*-
"""生成「三四年级适龄版」Python 课程题单。

输入：python_course_data.py（原 176 条记录）+ python_course_math.py（数学门槛与取舍）
输出：output/_archive/python-course-g34/ 下的 xlsx / md / txt（旧版，仅归档）
"""

import os
import sys
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python_course_data import CHAPTERS, MODULES  # noqa: E402
from python_course_math import MATH, MATH_TOPICS, NEW_MODULES  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "output", "_archive", "python-course-g34")
os.makedirs(OUT_DIR, exist_ok=True)

# 原模块 -> 适龄版模块（M14 数论整体剔除，M13 递归并入 N12）
OLD2NEW = {
    "M01": "N01", "M02": "N02", "M03": "N03", "M04": "N04", "M05": "N05",
    "M06": "N06", "M07": "N07", "M08": "N08", "M09": "N09", "M10": "N10",
    "M11": "N11", "M12": "N12", "M13": "N12", "M14": None, "M15": "N13",
}

# 原模块内教学顺序（与新模块一致）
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

TOPIC = {code: (name, grade, desc) for code, name, grade, desc in MATH_TOPICS}
NEW_MODULE_INFO = {m[0]: m for m in NEW_MODULES}
total_hours = sum(m[2] for m in NEW_MODULES)

PHASE_OF_NEW = {
    "N01": "① 会输出", "N02": "① 会输出", "N03": "② 会计算", "N04": "② 会计算",
    "N05": "③ 会判断", "N06": "④ 会循环", "N07": "④ 会循环", "N08": "④ 会循环",
    "N09": "⑤ 会存数据", "N10": "⑤ 会存数据", "N11": "⑥ 会处理文字",
    "N12": "⑦ 会封装", "N13": "⑧ 会排序",
}

GRADE_ORDER = {
    "5上": 1, "5下": 2, "6上": 3, "6下": 4, "7上": 5, "5上~9上": 6,
    "8上": 7, "初中": 8, "初中/信息": 9,
}
WHEN = {
    "T08": "五年级上册学完小数乘除后",
    "T10": "五年级下册学完分数加减后",
    "T11": "六年级上册学完百分数后",
    "T12": "六年级下册学完负数后",
    "T15": "五年级上册学完三角形/平行四边形面积后",
    "T16": "六年级上册学完圆后",
    "T17": "五年级下册学完体积与容积后",
    "T22": "五年级下册学完因数与倍数后",
    "T23": "初中（方程与函数）",
    "T24": "八年级上册（勾股定理与开方）",
    "T25": "七年级上册（乘方）",
    "T26": "初中信息课（进制）",
}

# ---------------------------------------------------------------- 组装记录
rows = []
for chap_no, (chap_title, chap_desc, items) in enumerate(CHAPTERS, start=1):
    for seq, it in enumerate(items, start=1):
        pid, name, module, kp, py, stars, advice, teach, note = it
        code, verdict, mnote = MATH[pid]
        rows.append(dict(chap_no=chap_no, chap=chap_title, chap_desc=chap_desc, seq=seq,
                         id=pid, name=name, module=module, kp=kp, py=py, stars=stars,
                         advice=advice, teach=teach, note=note,
                         mcode=code, verdict=verdict, mnote=mnote,
                         tname=TOPIC[code][0], tgrade=TOPIC[code][1]))

assert len(rows) == 176
missing = [r["id"] for r in rows if r["id"] not in MATH]
assert not missing, f"缺少数学标注: {set(missing)}"
covered = len({r["id"] for r in rows})
assert covered == 171, covered

# 重复题（原「跳过」）不进适龄清单
active = [r for r in rows if r["advice"] != "跳过"]
assert len(active) == 171

kept = [r for r in active if r["verdict"] in ("保留", "选做")]
excluded = [r for r in active if r["verdict"] == "剔除"]
print("保留+选做:", len(kept), "剔除:", len(excluded))
print("判定分布:", Counter(r["verdict"] for r in active))

# 排序：按新模块顺序，模块内沿用原教学顺序
by_key = {}
for r in rows:
    by_key.setdefault((r["module"], r["id"]), []).append(r)

ordered = []
for mcode in ["M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M11", "M12", "M13", "M14", "M15"]:
    for pid in ORDER[mcode]:
        for r in by_key.get((mcode, pid), []):
            if r["advice"] == "跳过":
                continue
            ordered.append(r)

assert len(ordered) == len(active), (len(ordered), len(active))
kept_sorted = [r for r in ordered if r["verdict"] in ("保留", "选做")]

# 新模块编号 + 模块内序号
for r in kept_sorted:
    r["new_module"] = OLD2NEW[r["module"]]
for i, r in enumerate(kept_sorted, start=1):
    r["no"] = i

mod_count = Counter(r["new_module"] for r in kept_sorted)
excl_count = Counter(r["mcode"] for r in excluded)

# ---------------------------------------------------------------- 样式
FONT_CN = "微软雅黑"
C_HEAD = "1F3864"
C_HEAD2 = "2F5597"
C_BAND = "EDF2FA"
C_ORANGE = "FCE4D6"
C_GREEN = "E2EFDA"
C_GRAY = "F2F2F2"
C_RED = "FBE2E2"
C_PHASE = ["DDEBF7", "E2EFDA", "FFF2CC", "FCE4D6"]

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
ADVICE_FILL = {"精讲": C_ORANGE, "必做": C_GREEN, "选做": C_GRAY}


def grade_text(g):
    return "不涉及" if g == "—" else g


def disp_len(text):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(text))


def row_height(cells, min_h=22, max_h=110, line_h=15.5, pad=6):
    lines = 1
    for text, width in cells:
        if text in (None, ""):
            continue
        capacity = max(4.0, width * 1.02)
        lines = max(lines, -(-disp_len(text) // capacity))
    return max(min_h, min(max_h, lines * line_h + pad))


def style_header(ws, row, ncols, height=28):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT_CN, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=C_HEAD)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = height


def write_table(ws, headers, widths):
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        ws.cell(row=1, column=i, value=h)
        ws.column_dimensions[get_column_letter(i)].width = w
    style_header(ws, 1, len(headers))
    ws.freeze_panes = "A2"
    return 2


def page_setup(ws):
    ws.print_title_rows = "1:1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


wb = Workbook()

# ---- 使用说明
ws = wb.active
ws.title = "使用说明"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 118

ws["B2"] = "Python 课程题单 · 三四年级适龄版"
ws["B2"].font = Font(name=FONT_CN, size=18, bold=True, color=C_HEAD)
ws.row_dimensions[2].height = 36

ws["B3"] = ("原 7 个题单共 171 道题（去重后）→ 保留 %d 道、选做 %d 道，剔除 %d 道超纲题"
            % (sum(1 for r in kept_sorted if r["verdict"] == "保留"),
               sum(1 for r in kept_sorted if r["verdict"] == "选做"), len(excluded)))
ws["B3"].font = Font(name=FONT_CN, size=10, color="595959")
ws.row_dimensions[3].height = 22

lines = [
    ("一、筛选口径（为什么这样筛）", True),
    ("按人教版小学数学进度，以「四年级下册学完」为上限。判定只看题目要求孩子理解的数学概念，"
     "不看孩子要不要手算——计算都交给 Python，所以平均数、速度、单价这类「概念够、算得麻烦」的题保留。", False),
    ("三类结论：保留（数学够、代码量合适）；选做（数学够，但代码偏长或偏抽象，学有余力再做）；"
     "剔除（数学超纲，等学到那个年级再回来）。", False),
    ("", False),
    ("二、被剔除的主要是什么（共 %d 道）" % len(excluded), True),
    ("1. 百分数类：死亡率、增长率、相似度、百分比统计 —— 六年级上册。", False),
    ("2. 圆、球、体积容积类：圆周长面积、球体积、圆柱装水 —— 五年级下册到六年级上册。", False),
    ("3. 质数、因数、倍数类：素数判定、质因数分解、完全数、素数对 —— 五年级下册。这是原第 6 章的主体。", False),
    ("4. 负数、方程、平方根类：判断正负、绝对值、一元二次方程、不定方程、两点距离 —— 六年级下册到八年级。", False),
    ("5. 分数运算类：级数求和、分数数列、连分数、Hermite 多项式 —— 五年级下册。", False),
    ("6. 进制与乘方类：二进制分类、进制转换、多项式求值 —— 初中。", False),
    ("", False),
    ("三、五个工作表怎么用", True),
    ("① 适龄刷题顺序：主讲义，%d 道题按 N01→N13 排好，带「数学知识点」和「年级」两列，一眼能看出这题在用什么数学。" % len(kept_sorted), False),
    ("② 课程大纲：13 个模块的课时、理论要点、例题、过关标准；合计 %.1f 课时。", False),
    ("③ 按章节对照：原 7 章全部 176 条都在，带「判定」列，方便和洛谷题单逐条对。", False),
    ("④ 剔除清单：每道被剔除的题写明「用到什么数学、几年级学、什么时候可以回来做」。", False),
    ("⑤ 数学知识点表：%d 个数学知识点与题量的对应关系，用来判断哪块数学是瓶颈。" % len(MATH_TOPICS), False),
    ("", False),
    ("四、给三四年级上课的额外提醒", True),
    ("1. 一次课 60~75 分钟就够，别按成人节奏排 1.5 小时；理论 15 分钟 + 一起写 1 道 + 独立 1~2 道。", False),
    ("2. 打字慢是主要瓶颈。前两个模块可以只改代码里的数字和文字，不要求从零敲。", False),
    ("3. 多用「改一改」而不是「写一写」：给出能跑的代码，让孩子改条件、改输出，建立因果感。", False),
    ("4. 每题做完让孩子用自己的话讲一遍「这行在干什么」，讲不清就是没懂。", False),
    ("5. 被剔除的题不是废弃：等五年级学了因数倍数，第 6 章那批质数题可以整批回来做。", False),
]
lines = [(t % total_hours if "%.1f" in t else t, h) for t, h in lines]
r = 5
for text, is_head in lines:
    cell = ws.cell(row=r, column=2, value=text)
    if is_head:
        cell.font = Font(name=FONT_CN, size=11, bold=True, color=C_HEAD2)
        ws.row_dimensions[r].height = 26
    else:
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = row_height([(cell.value, 118)], min_h=20)
    r += 1

# ---- 适龄刷题顺序
ws = wb.create_sheet("适龄刷题顺序")
headers = ["序号", "阶段", "模块", "题号", "题目", "知识点（概念）", "Python 语法点",
           "数学知识点", "年级", "难度", "建议", "教学要点"]
widths = [6, 12, 6, 10, 32, 26, 24, 26, 9, 7, 7, 44]
row_i = write_table(ws, headers, widths)

prev = None
band_idx = 0
for r in kept_sorted:
    if r["new_module"] != prev:
        band_idx += 1
        prev = r["new_module"]
    band = C_BAND if band_idx % 2 == 1 else "FFFFFF"
    final_advice = "选做" if r["verdict"] == "选做" else r["advice"]
    values = [r["no"], PHASE_OF_NEW[r["new_module"]], r["new_module"], r["id"], r["name"],
              r["kp"], r["py"], r["tname"], grade_text(r["tgrade"]), "★" * r["stars"], final_advice, r["teach"]]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=band)
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (2, 5, 6, 7, 8, 12),
                                   horizontal="center" if c in (1, 3, 4, 9, 10, 11) else "left")
    ws.cell(row=row_i, column=4).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD2)
    ws.cell(row=row_i, column=10).font = Font(name="Segoe UI Symbol", size=9, color="C55A11")
    adv = ws.cell(row=row_i, column=11)
    adv.fill = PatternFill("solid", fgColor=ADVICE_FILL[final_advice])
    adv.font = Font(name=FONT_CN, size=10, bold=True)
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=26, max_h=90)
    row_i += 1

ws.auto_filter.ref = f"A1:L{row_i - 1}"
page_setup(ws)

# ---- 课程大纲
ws = wb.create_sheet("课程大纲")
headers = ["模块", "名称", "课时", "理论讲解要点", "精讲例题", "配套练习", "过关标准"]
widths = [7, 16, 6, 58, 22, 52, 40]
row_i = write_table(ws, headers, widths)

for i, (mcode, mname, hours, theory, demo, practice, standard) in enumerate(NEW_MODULES):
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

total_hours = sum(m[2] for m in NEW_MODULES)
ws.cell(row=row_i, column=1, value="合计")
ws.cell(row=row_i, column=2, value="约 %d 次课（每次 60~75 分钟）" % round(total_hours / 1.25))
ws.cell(row=row_i, column=3, value=total_hours)
for c in range(1, 8):
    ws.cell(row=row_i, column=c).fill = PatternFill("solid", fgColor="DDEBF7")
    ws.cell(row=row_i, column=c).border = BORDER
    ws.cell(row=row_i, column=c).font = Font(name=FONT_CN, size=10, bold=True, color=C_HEAD)
    ws.cell(row=row_i, column=c).alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[row_i].height = 26
page_setup(ws)

# ---- 按章节对照（全量）
ws = wb.create_sheet("按章节对照")
headers = ["章节", "章内序号", "题号", "题目", "原模块", "适龄模块", "判定", "数学知识点", "年级"]
widths = [16, 8, 10, 38, 8, 9, 8, 28, 10]
row_i = write_table(ws, headers, widths)

VERDICT_FILL = {"保留": C_GREEN, "选做": C_GRAY, "剔除": C_RED, "跳过": "EFEFEF"}
chap_fill = {cn: C_PHASE[i % len(C_PHASE)] for i, cn in enumerate(sorted({x["chap_no"] for x in rows}))}

for r in rows:
    if r["advice"] == "跳过":
        verdict = "跳过"
    else:
        verdict = r["verdict"]
    new_mod = OLD2NEW[r["module"]] or "—"
    values = [r["chap"], r["seq"], r["id"], r["name"], r["module"], new_mod, verdict,
              r["tname"], grade_text(r["tgrade"])]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=chap_fill[r["chap_no"]])
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (1, 4, 8),
                                   horizontal="center" if c in (1, 2, 3, 5, 6, 7, 9) else "left")
    vc = ws.cell(row=row_i, column=7)
    vc.fill = PatternFill("solid", fgColor=VERDICT_FILL[verdict])
    vc.font = Font(name=FONT_CN, size=10, bold=True)
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=22, max_h=60)
    row_i += 1

ws.auto_filter.ref = f"A1:I{row_i - 1}"
page_setup(ws)

# ---- 剔除清单
ws = wb.create_sheet("剔除清单")
headers = ["题号", "题目", "原章节", "原模块", "数学知识点", "年级", "什么时候可以回来做", "说明"]
widths = [10, 36, 16, 8, 30, 10, 30, 34]
row_i = write_table(ws, headers, widths)

excluded_sorted = sorted(excluded, key=lambda x: (GRADE_ORDER.get(x["tgrade"], 99), x["chap_no"], x["seq"]))
for r in excluded_sorted:
    values = [r["id"], r["name"], r["chap"], r["module"], r["tname"], grade_text(r["tgrade"]),
              WHEN.get(r["mcode"], "—"), r["mnote"]]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=C_RED if row_i % 2 == 1 else "FFF5F5")
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (2, 3, 5, 7, 8),
                                   horizontal="center" if c in (1, 4, 6) else "left")
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=24, max_h=70)
    row_i += 1

ws.auto_filter.ref = f"A1:H{row_i - 1}"
page_setup(ws)

# ---- 数学知识点表
ws = wb.create_sheet("数学知识点表")
headers = ["代码", "数学知识点", "年级", "适龄题数", "剔除题数", "说明"]
widths = [7, 40, 12, 9, 9, 56]
row_i = write_table(ws, headers, widths)

kept_by_topic = Counter(r["mcode"] for r in kept_sorted)
for i, (code, name, grade, desc) in enumerate(MATH_TOPICS):
    ok = kept_by_topic.get(code, 0)
    bad = excl_count.get(code, 0)
    values = [code, name, grade_text(grade), ok, bad, desc]
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color="262626")
        cell.fill = PatternFill("solid", fgColor=C_BAND if i % 2 == 0 else "FFFFFF")
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in (2, 6),
                                   horizontal="center" if c in (1, 3, 4, 5) else "left")
    if bad and not ok:
        for c in range(1, 7):
            ws.cell(row=row_i, column=c).font = Font(name=FONT_CN, size=10, color="9C0006")
    ws.row_dimensions[row_i].height = row_height(
        [(values[i], widths[i]) for i in range(len(values))], min_h=22, max_h=50)
    row_i += 1

page_setup(ws)

xlsx_path = os.path.join(OUT_DIR, "Python题单-三四年级适龄版.xlsx")
wb.save(xlsx_path)

# ---------------------------------------------------------------- Markdown
md = []
md.append("# Python 课程题单（三四年级适龄版）\n")
md.append("> 原题单：洛谷 401《信息学奥赛一本通》第 1~7 章，171 道不重复题。  ")
md.append("> 筛选口径：人教版数学，四年级下册为上限；只判「要不要理解某个数学概念」，计算交给程序。  ")
md.append("> 结果：保留 %d 道、选做 %d 道、剔除 %d 道。\n" % (
    sum(1 for r in kept_sorted if r["verdict"] == "保留"),
    sum(1 for r in kept_sorted if r["verdict"] == "选做"), len(excluded)))
md.append("## 一、13 个模块总览（约 %.1f 课时）\n" % total_hours)
md.append("| 模块 | 名称 | 课时 | 题数 | 对应数学 |")
md.append("|---|---|---|---|---|")
MATH_OF_MODULE = {
    "N01": "无", "N02": "读数、加法", "N03": "有余数除法、数位", "N04": "小数意义与加减（四下）",
    "N05": "比较、余数、三角形三边关系（四下）、年月日（三下）", "N06": "平均数（四下）、连加",
    "N07": "整数加减、倍数", "N08": "数位、余数、三位数与四位数", "N09": "平均数、单价×数量",
    "N10": "数的比较与加法", "N11": "几乎无（ASCII 编码属信息常识）", "N12": "数位和、1+2+…+N",
    "N13": "比较与名次",
}
for mcode, mname, hours, theory, demo, practice, standard in NEW_MODULES:
    md.append("| %s | %s | %.1f | %d | %s |" % (mcode, mname, hours, mod_count.get(mcode, 0),
                                              MATH_OF_MODULE[mcode]))
md.append("")
md.append("按每次课 60~75 分钟算，约 %d 次课。\n" % round(total_hours / 1.25))

md.append("## 二、逐模块：讲什么、做哪些题\n")
for mcode, mname, hours, theory, demo, practice, standard in NEW_MODULES:
    md.append("### %s %s（%.1f 课时，%d 题）\n" % (mcode, mname, hours, mod_count.get(mcode, 0)))
    md.append("**理论讲解要点**：%s\n" % theory)
    md.append("**精讲例题**：%s\n" % demo)
    md.append("**过关标准**：%s\n" % standard)
    md.append("| # | 题号 | 题目 | 知识点 | 数学知识点（年级） | 难度 | 建议 |")
    md.append("|---|---|---|---|---|---|---|")
    k = 0
    for r in kept_sorted:
        if r["new_module"] != mcode:
            continue
        k += 1
        advice = "选做" if r["verdict"] == "选做" else r["advice"]
        gt = grade_text(r["tgrade"])
        suffix = "" if gt == "不涉及" else "（%s）" % gt
        md.append("| %d | %s | %s | %s | %s%s | %s | %s |" % (
            k, r["id"], r["name"].replace("|", "/"), r["kp"], r["tname"], suffix,
            "★" * r["stars"], advice))
    md.append("")

md.append("## 三、被剔除的 %d 道题：卡在哪块数学\n" % len(excluded))
md.append("| 数学知识点 | 年级 | 题数 | 什么时候可以回来做 |")
md.append("|---|---|---|---|")
for code, cnt in sorted(excl_count.items(), key=lambda kv: GRADE_ORDER.get(TOPIC[kv[0]][1], 99)):
    md.append("| %s | %s | %d | %s |" % (TOPIC[code][0], TOPIC[code][1], cnt, WHEN.get(code, "—")))
md.append("")
md.append("**按题号的完整清单见 Excel 的「剔除清单」工作表**，每道题都写了具体原因。\n")

md.append("## 四、给三四年级的排课建议\n")
md.append("1. 一次课 60~75 分钟：理论 15 分钟 + 一起写 1 道 + 独立 1~2 道 + 讲评 10 分钟。")
md.append("2. 前两个模块允许「改代码」而不是「从零写」：改数字、改文字、改条件，先建立因果感。")
md.append("3. 每次只引入一个新语法，其余时间用旧语法做题；新语法第一次出现必须用「精讲」题示范。")
md.append("4. 每个模块结束用 1 道「必做」题限时独立完成，作为过关检验。")
md.append("5. 数学是瓶颈时先停编程：比如学 N07 之前确认孩子会算「一个数的一半」，学 N09 之前确认会求平均数。")
md.append("6. 被剔除的第 6 章质数题，等五年级下册学完「因数与倍数」可以整批回来做，不用重学语法。")
md.append("")

md_path = os.path.join(OUT_DIR, "Python课程教学大纲-三四年级.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md))

txt_path = os.path.join(OUT_DIR, "适龄刷题顺序-纯题号.txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(r["id"] for r in kept_sorted) + "\n")

print("OK")
print("xlsx:", xlsx_path)
print("md  :", md_path)
print("txt :", txt_path)
print("modules:", {k: mod_count[k] for k in [m[0] for m in NEW_MODULES]})
print("hours:", total_hours)
