# -*- coding: utf-8 -*-
"""生成「三四年级适龄版 v2（逐题读题干后精筛）」。

输入：
  tools/problems_176.json   176 条记录的章/节归属
  tools/verdicts/*.json     逐题阅读洛谷题干后的判定（pid -> 记录）
  tools/python_course_data.py  知识点、Python 语法点、教学要点
输出：output/Python课程/三四年级大纲v2/ 下的 xlsx / md / txt
"""

import glob
import json
import math
import os
import sys
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python_course_data import CHAPTERS  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "output", "Python课程", "三四年级大纲v2")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------- 输入
META = json.load(open(os.path.join(ROOT, "tools", "problems_176.json"), encoding="utf-8"))
SEC = {(m["chap_no"], m["pid"]): m["sec"] for m in META}

VERD = OrderedDict()
for path in sorted(glob.glob(os.path.join(ROOT, "tools", "verdicts", "*.json"))):
    data = json.load(open(path, encoding="utf-8"))
    for it in data:
        pid = it["pid"].strip()
        it["pid"] = pid
        it["title"] = it.get("title", "").replace(pid, "", 1).strip() if it.get("title", "").startswith(pid) else it.get("title", "")
        VERD.setdefault(pid, it)
print("verdict 文件数:", len(glob.glob(os.path.join(ROOT, "tools", 'verdicts', '*.json'))), "条数:", len(VERD))

# 人工复核后的修订（覆盖模型判定）
CORR_PATH = os.path.join(ROOT, "tools", "verdicts_corrections.json")
if os.path.exists(CORR_PATH):
    corr = json.load(open(CORR_PATH, encoding="utf-8"))
    for pid, patch in corr.items():
        VERD.setdefault(pid, {"pid": pid})
        VERD[pid].update(patch)
    print("已应用人工修订:", len(corr), sorted(corr))

# ---------------------------------------------------------------- 模块定义
# 原 15 模块 -> 适龄 13 模块（M14 数论整块剔除，M13 递归并入 N12）
OLD2NEW = {
    "M01": "N01", "M02": "N02", "M03": "N03", "M04": "N04", "M05": "N05",
    "M06": "N06", "M07": "N07", "M08": "N08", "M09": "N09", "M10": "N10",
    "M11": "N11", "M12": "N12", "M13": "N12", "M14": None, "M15": "N13",
}

CONTENT = {
    "N01": "输出与格式",
    "N02": "输入与变量",
    "N03": "整数运算·数位",
    "N04": "小数与格式",
    "N05": "分支判断",
    "N06": "循环·统计",
    "N07": "循环·模拟",
    "N08": "枚举与数位",
    "N09": "一维列表",
    "N10": "二维列表·矩阵",
    "N11": "字符串",
    "N12": "函数·递归",
    "N13": "排序与记录",
}

PHASE = {
    "N01": "① 会输出", "N02": "① 会输出", "N03": "② 会计算", "N04": "② 会计算",
    "N05": "③ 会判断", "N06": "④ 会循环", "N07": "④ 会循环", "N08": "④ 会循环",
    "N09": "⑤ 会存数据", "N10": "⑤ 会存数据", "N11": "⑥ 会处理文字",
    "N12": "⑦ 会封装", "N13": "⑧ 会排序",
}

MODULE_NAME = {
    "N01": "输出与第一行代码",
    "N02": "输入、变量与赋值",
    "N03": "整数运算、整除与数位",
    "N04": "小数与格式化输出",
    "N05": "分支结构：让程序做选择",
    "N06": "循环基础：重复做同一件事",
    "N07": "循环进阶：while、递推与模拟",
    "N08": "枚举与数位处理",
    "N09": "一维列表：把数据存起来",
    "N10": "二维列表：表格与矩阵",
    "N11": "字符串处理",
    "N12": "函数与递归",
    "N13": "排序与记录",
}

THEORY = {
    "N01": "print 与字符串；引号必须是英文；一行一条语句；跑一次改一次，看屏幕变化。不涉及数学。",
    "N02": "input() 读进来是字符串；int() 转换；split 拆开一行里的多个数；变量是贴了名字的盒子。数学只用到读数和加法。",
    "N03": "// 是整除、% 是余数，对应三年级下的「有余数除法」；用 //10 和 %10 拆数位；再讲 ord/chr 与 True/False。",
    "N04": "小数点的位置与位数；f-string 保留 k 位；四舍五入与去尾的区别；对齐输出。对应四下「小数的意义和性质」「小数加减法」。",
    "N05": "if/elif/else；比较与 and/or；判断树；边界值。数学用到比较大小、余数、三角形三边关系（四下）、年月日与闰年（三下）、单价与分段计费。",
    "N06": "for + range；累加器、计数器、打擂台找最值；循环里套 if。数学对应四下「平均数」和三年级的连加连减。",
    "N07": "while 与「不知道做几次」；递推（斐波那契）；状态模拟（药房库存）；边读边更新。数学只用整数加减与倍数关系。",
    "N08": "枚举：把所有可能试一遍；拆数位模板；数位反转、数位统计；画图形。数学用到数位、余数、三位数/四位数。",
    "N09": "为什么要把数据存起来；下标从 0 开始；遍历、求和、最值；标记数组；去重；桶计数。数学用到平均数（四下）、单价×数量（四上）。",
    "N10": "列表的列表；matrix[i][j] 先行后列；双重循环读入输出；转置、边界元素、鞍点。数学只是数的比较与加法。",
    "N11": "字符串不可变；索引与切片；遍历；find/count/replace/split/join；大小写；字符分类。几乎不涉及数学。",
    "N12": "def、参数、return；把重复逻辑装进盒子；递归的出口与规模缩小。数学只用到数位和、1+2+…+N。",
    "N13": "sorted 与 key；多条记录（姓名+分数）；多关键字排序；稳定排序。数学用到比较大小与名次。",
}

STANDARD = {
    "N01": "能独立写出 3 行以上输出，能自己发现引号写错。",
    "N02": "能读懂「输入一行两个整数」，知道为什么 input() 不能直接相加。",
    "N03": "能纯用 // 和 % 拆出任意整数的每一位，能解释 7//2 和 7/2 的差别。",
    "N04": "看到「保留 k 位小数」能写出 f-string；知道 int() 是去尾不是四舍五入。",
    "N05": "能把「且/或/否则」翻译成分支；三角形、闰年这类条件不漏边界。",
    "N06": "能手写「读 n 个数求和/求最值/计数」，讲得清 sum 为什么从 0 开始。",
    "N07": "能判断该用 for 还是 while；能维护 2~3 个状态变量并说清含义。",
    "N08": "能写出「取个位→砍掉个位」的循环，能说清枚举范围怎么定。",
    "N09": "能把「读 n 个数」改写成先存列表再处理；理解下标越界。",
    "N10": "能独立写出矩阵读入、输出、转置；能解释 matrix[i][j] 与 matrix[j][i] 的区别。",
    "N11": "能判断该按字符还是按单词处理；会用 split/join 做整句变形。",
    "N12": "能把 10 行以上的重复逻辑改成函数；能写数位和的递归并说清什么时候停。",
    "N13": "能把「姓名+分数」配对排序，并按第二关键字处理并列。",
}

MODULE_ORDER = ["N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08",
                "N09", "N10", "N11", "N12", "N13"]

# ---------------------------------------------------------------- 组装
rows = []
for chap_no, (chap_title, chap_desc, items) in enumerate(CHAPTERS, start=1):
    for seq, it in enumerate(items, start=1):
        pid, name, module, kp, py, stars, advice, teach, note = it
        v = VERD.get(pid)
        rows.append(dict(chap_no=chap_no, chap=chap_title, seq=seq, id=pid, name=name,
                         module=module, kp=kp, py=py, stars=stars, advice=advice,
                         teach=teach, note=note, sec=SEC.get((chap_no, pid), ""),
                         v=v,
                         verdict=(v or {}).get("verdict", "缺"),
                         grade=(v or {}).get("min_grade", "—"),
                         topics=(v or {}).get("math_topics", []),
                         reason=(v or {}).get("reason", ""),
                         pyfocus=(v or {}).get("py_focus", ""),
                         new_module=OLD2NEW[module]))

assert len(rows) == 176, len(rows)
missing = sorted({r["id"] for r in rows if r["v"] is None})
assert not missing, f"缺判定: {missing}"

# 重复题（同一题号出现两次）只保留第一次
seen, active = set(), []
for r in rows:
    if r["id"] in seen:
        r["verdict"] = "跳过"
        continue
    seen.add(r["id"])
    active.append(r)
assert len(active) == 171, len(active)

kept = [r for r in active if r["verdict"] in ("保留", "选做")]
excluded = [r for r in active if r["verdict"] == "剔除"]

for r in active:
    r["new_module"] = OLD2NEW[r["module"]]
by_mod = OrderedDict((m, []) for m in MODULE_ORDER)
for r in kept:
    by_mod[r["new_module"]].append(r)

ADV_RANK = {"精讲": 0, "必做": 1, "选做": 2}
for m, lst in by_mod.items():
    lst.sort(key=lambda r: (ADV_RANK.get(r["advice"], 3), r["stars"], r["chap_no"], r["seq"]))

ordered = [r for m in MODULE_ORDER for r in by_mod[m]]
for i, r in enumerate(ordered, start=1):
    r["no"] = i

mod_count = Counter(r["new_module"] for r in ordered)
HOURS = {m: round(max(1.5, 1.5 + 0.15 * mod_count[m]) * 2) / 2 for m in MODULE_ORDER}
# 至少 2 个课时（讲 + 练一次课）
total_hours = sum(HOURS.values())

print("保留+选做:", len(kept), "剔除:", len(excluded), "课时:", total_hours)
print("判定分布:", Counter(r["verdict"] for r in active))
print("模块题数:", dict(mod_count))

# ---------------------------------------------------------------- 样式
FONT_CN = "微软雅黑"
C_HEAD = "1F3864"
C_HEAD2 = "2F5597"
C_BAND = "EDF2FA"
C_ORANGE = "FCE4D6"
C_GREEN = "E2EFDA"
C_GRAY = "F2F2F2"
C_RED = "FBE2E2"
C_PHASE = ["DDEBF7", "E2EFDA", "FFF2CC", "FCE4D6", "EDE7F6", "E0F2F1", "FBE9E7"]

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
ADVICE_FILL = {"精讲": C_ORANGE, "必做": C_GREEN, "选做": C_GRAY}
VERDICT_FILL = {"保留": C_GREEN, "选做": C_GRAY, "剔除": C_RED, "跳过": "EFEFEF"}


def disp_len(text):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(text))


def row_height(cells, min_h=22, max_h=110, line_h=15.5, pad=6):
    lines = 1
    for text, width in cells:
        if text in (None, ""):
            continue
        capacity = max(4.0, width * 1.02)
        lines = max(lines, math.ceil(disp_len(text) / capacity))
    return max(min_h, min(max_h, lines * line_h + pad))


def style_header(ws, row, ncols, height=30):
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


def put_row(ws, row_i, values, widths, fills=None, center=(), wrap=(), bold=(), colors=None):
    for c, v in enumerate(values, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT_CN, size=10, color=(colors or {}).get(c, "262626"),
                         bold=c in bold)
        cell.fill = PatternFill("solid", fgColor=(fills or {}).get(c, "FFFFFF"))
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=c in wrap,
                                   horizontal="center" if c in center else "left")
    ws.row_dimensions[row_i].height = row_height(
        [(values[i - 1], widths[i - 1]) for i in range(1, len(values) + 1)],
        min_h=24, max_h=100)


def fmt_topics(topics):
    return "、".join(topics) if topics else "—"


def grade_text(g):
    return "不涉及" if g in ("—", "", None) else g


wb = Workbook()

# ================================================================ 使用说明
ws = wb.active
ws.title = "使用说明"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 120

n_keep = sum(1 for r in kept if r["verdict"] == "保留")
n_opt = sum(1 for r in kept if r["verdict"] == "选做")

ws["B2"] = "Python 课程题单 · 三四年级适龄版（精筛）"
ws["B2"].font = Font(name=FONT_CN, size=18, bold=True, color=C_HEAD)
ws.row_dimensions[2].height = 38

ws["B3"] = ("洛谷《信息学奥赛一本通》第一部分 第 1~7 章共 176 条题单记录（171 道不重复题）→ "
            "逐题读题干后：保留 %d 道、选做 %d 道、剔除 %d 道" % (n_keep, n_opt, len(excluded)))
ws["B3"].font = Font(name=FONT_CN, size=10, color="595959")
ws.row_dimensions[3].height = 24

lines = [
    ("一、这次和上一版有什么不同", True),
    ("上一版只看标题和洛谷题单的粗分类；这一版把 171 道题的题干逐条打开读过，"
     "按「解题时孩子必须理解哪个数学概念」逐题判定，所以能把标题看不出来的超纲题也筛掉"
     "（例如「救援」要算两点间距离、「白细胞计数」要理解平均数与偏差）。", False),
    ("", False),
    ("二、判定口径", True),
    ("上限是「四年级下册学完」（人教版）。只看数学概念，不看手算难度——计算交给 Python。", False),
    ("· 保留：数学概念都在四下以内，代码量也合适，直接进课堂。", False),
    ("· 选做：主体是编程，但会顺带碰到一点超纲算术（小数乘除、乘方、比例），可以跳过那个点或学有余力再做。", False),
    ("· 剔除：解题必须理解超纲概念（质数因数、百分数、圆与体积、分数、方程、根号与坐标、负数、进制、乘方），等学到再回来。", False),
    ("", False),
    ("三、剔除集中在哪几块数学（共 %d 道）" % len(excluded), True),
    ("1. 质数/因数/倍数/约数：素数判定、质因数分解、完全数、素数对 —— 五年级下册。这是原第 6 章的主体。", False),
    ("2. 百分数：死亡率、增长率、有效率、相似度、利息 —— 六年级上册。", False),
    ("3. 圆、球、圆柱：圆周长面积、球体积、圆柱装水 —— 五下到六上。", False),
    ("4. 分数：1/k 级数求和、分数序列、分数加减表达式 —— 五年级下册。", False),
    ("5. 方程：一元二次、不定方程、一次方程组 —— 初中。", False),
    ("6. 根号/勾股/坐标：两点距离、线段长度、铺地毯、点和正方形 —— 初中。", False),
    ("7. 负数、乘方、进制：判断正负、绝对值、n 次幂、二进制分类与进制转换 —— 六下到初中。", False),
    ("", False),
    ("四、七个工作表怎么用", True),
    ("① 刷题顺序：主讲义。%d 道题按 N01→N13 排好，每题带「内容分类」「章节」「数学知识点」「年级」，"
     "照着从上往下上就行。" % len(ordered), False),
    ("② 章节总览：7 章 × 节的题量与保留/剔除统计，用来回答「这一章还能上多少」。", False),
    ("③ 全题目判定：176 条全在，一条一行，带判定与理由，方便和洛谷题单逐条对。", False),
    ("④ 剔除清单：每道被剔除的题写明「用了什么数学、几年级学、什么时候能回来做」。", False),
    ("⑤ 课程大纲：13 个模块的课时、理论要点、精讲例题、过关标准；合计 %.1f 课时。" % total_hours, False),
    ("⑥ 数学知识点表：知识点 → 年级 → 保留/剔除题数，用来看哪块数学是瓶颈。", False),
    ("", False),
    ("五、给三四年级上课的提醒", True),
    ("1. 一次课 60~75 分钟：理论 15 分钟 + 一起写 1 道 + 独立 1~2 道 + 讲评 10 分钟。", False),
    ("2. 打字慢是主要瓶颈。前两个模块允许「改代码」而不是「从零写」。", False),
    ("3. 每次只引入一个新语法，其余时间用旧语法做题；新语法第一次出现必须用「精讲」题示范。", False),
    ("4. 每题做完让孩子用自己的话讲一遍「这行在干什么」，讲不清就是没懂。", False),
    ("5. 被剔除的题不是废弃：五年级下册学完因数倍数，第 6 章那批题可以整批回来做。", False),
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
        ws.row_dimensions[r].height = row_height([(text, 120)], min_h=20, max_h=80)
    r += 1

# ================================================================ 刷题顺序
ws = wb.create_sheet("刷题顺序")
headers = ["序号", "阶段", "模块", "内容分类", "章节", "题号", "题目",
           "知识点（概念）", "Python 语法点", "数学知识点", "年级", "难度", "建议", "教学要点"]
widths = [6, 11, 6, 13, 15, 9, 30, 24, 22, 24, 8, 7, 7, 40]
row_i = write_table(ws, headers, widths)

prev, band_idx = None, 0
mod_first = {}
for rr in ordered:
    if rr["new_module"] != prev:
        band_idx += 1
        prev = rr["new_module"]
        mod_first.setdefault(rr["new_module"], rr["no"])
    band = C_BAND if band_idx % 2 == 1 else "FFFFFF"
    advice = "选做" if rr["verdict"] == "选做" else rr["advice"]
    values = [rr["no"], PHASE[rr["new_module"]], rr["new_module"], CONTENT[rr["new_module"]],
              rr["sec"], rr["id"], rr["name"], rr["kp"], rr["py"],
              fmt_topics(rr["topics"]), grade_text(rr["grade"]), "★" * rr["stars"],
              advice, rr["teach"]]
    fills = {i: band for i in range(1, 15)}
    fills[13] = ADVICE_FILL.get(advice, C_GRAY)
    put_row(ws, row_i, values, widths, fills=fills,
            center=(1, 3, 6, 11, 12, 13), wrap=(2, 4, 5, 7, 8, 9, 10, 14),
            bold=(6, 13), colors={6: C_HEAD2})
    row_i += 1

ws.auto_filter.ref = "A1:N%d" % (row_i - 1)
page_setup(ws)

# ================================================================ 章节总览
ws = wb.create_sheet("章节总览")
headers = ["章", "节", "题数", "保留", "选做", "剔除", "这一章练什么（内容分类）"]
widths = [22, 26, 8, 8, 8, 8, 56]
row_i = write_table(ws, headers, widths)

chap_stats = OrderedDict()
for r0 in active:
    key = (r0["chap_no"], r0["chap"], r0["sec"])
    st = chap_stats.setdefault(key, {"n": 0, "保留": 0, "选做": 0, "剔除": 0, "mods": Counter()})
    st["n"] += 1
    st[r0["verdict"]] += 1
    if r0["new_module"]:
        st["mods"][CONTENT[r0["new_module"]]] += 1

chap_idx = 0
for (chap_no, chap, sec), st in chap_stats.items():
    top = "、".join(k for k, _ in st["mods"].most_common(3)) or "—"
    values = [chap, sec, st["n"], st["保留"], st["选做"], st["剔除"], top]
    fills = {i: C_PHASE[(chap_no - 1) % len(C_PHASE)] for i in (1, 2)}
    put_row(ws, row_i, values, widths, fills=fills, center=(3, 4, 5, 6), wrap=(1, 2, 7))
    row_i += 1

# 合计
values = ["合计", "7 章 %d 节" % len(chap_stats), len(active),
          sum(st["保留"] for st in chap_stats.values()),
          sum(st["选做"] for st in chap_stats.values()),
          sum(st["剔除"] for st in chap_stats.values()), ""]
put_row(ws, row_i, values, widths, fills={i: "DDEBF7" for i in range(1, 8)},
        center=(3, 4, 5, 6), bold=(1, 3, 4, 5, 6))
row_i += 1
page_setup(ws)

# ================================================================ 全题目判定
ws = wb.create_sheet("全题目判定")
headers = ["章节", "节", "章内序", "题号", "题目", "适龄模块", "判定", "数学知识点", "年级", "理由", "Python 落点"]
widths = [18, 22, 7, 9, 30, 8, 7, 26, 8, 34, 18]
row_i = write_table(ws, headers, widths)

for r0 in rows:
    verdict = r0["verdict"]
    values = [r0["chap"], r0["sec"], r0["seq"], r0["id"], r0["name"],
              r0["new_module"] or "—", verdict, fmt_topics(r0["topics"]),
              grade_text(r0["grade"]) if verdict != "跳过" else "—",
              r0["reason"] or "同一题号在题单里出现两次，只保留第一次", r0["pyfocus"]]
    fills = {i: C_PHASE[(r0["chap_no"] - 1) % len(C_PHASE)] for i in (1, 2)}
    fills[7] = VERDICT_FILL.get(verdict, "FFFFFF")
    put_row(ws, row_i, values, widths, fills=fills,
            center=(3, 4, 6, 7, 9), wrap=(1, 2, 5, 8, 10, 11), bold=(7,))
    row_i += 1

ws.auto_filter.ref = "A1:K%d" % (row_i - 1)
page_setup(ws)

# ================================================================ 剔除清单
ws = wb.create_sheet("剔除清单")
headers = ["题号", "题目", "章节", "节", "数学知识点", "年级", "什么时候可以回来做", "为什么剔除"]
widths = [9, 28, 18, 22, 26, 8, 24, 36]
row_i = write_table(ws, headers, widths)

WHEN = {
    "5上": "五年级上册",
    "5下": "五年级下册（因数与倍数 / 分数）",
    "6上": "六年级上册（百分数 / 圆）",
    "6下": "六年级下册（负数 / 圆柱圆锥）",
    "初中": "初中（方程 / 根号 / 坐标 / 乘方）",
}
excluded_sorted = sorted(excluded, key=lambda x: (x["chap_no"], x["seq"]))
for r0 in excluded_sorted:
    values = [r0["id"], r0["name"], r0["chap"], r0["sec"], fmt_topics(r0["topics"]),
              grade_text(r0["grade"]), WHEN.get(r0["grade"], "—"), r0["reason"]]
    put_row(ws, row_i, values, widths, fills={i: "FFF5F5" for i in range(1, 9)},
            center=(1, 6), wrap=(2, 3, 4, 5, 7, 8), bold=(1,))
    row_i += 1

ws.auto_filter.ref = "A1:H%d" % (row_i - 1)
page_setup(ws)

# ================================================================ 课程大纲
ws = wb.create_sheet("课程大纲")
headers = ["模块", "名称", "课时", "题数", "理论讲解要点", "精讲例题", "配套练习", "过关标准"]
widths = [7, 18, 6, 6, 50, 26, 40, 34]
row_i = write_table(ws, headers, widths)

for i, m in enumerate(MODULE_ORDER):
    lst = by_mod[m]
    demo = [x for x in lst if x["advice"] == "精讲"][:2] or lst[:1]
    practice = [x for x in lst if x not in demo]
    values = [m, MODULE_NAME[m], HOURS[m], len(lst), THEORY[m],
              "、".join("%s %s" % (x["id"], x["name"]) for x in demo),
              "、".join("%s %s" % (x["id"], x["name"]) for x in practice[:12]) or "—",
              STANDARD[m]]
    put_row(ws, row_i, values, widths,
            fills={i2: (C_BAND if i % 2 == 0 else "FFFFFF") for i2 in range(1, 9)},
            center=(1, 3, 4), wrap=(2, 5, 6, 7, 8), bold=(1, 2), colors={1: C_HEAD2})
    row_i += 1

values = ["合计", "约 %d 次课（每次 60~75 分钟）" % round(total_hours / 1.25), total_hours,
          len(ordered), "", "", "", ""]
put_row(ws, row_i, values, widths, fills={i: "DDEBF7" for i in range(1, 9)},
        center=(1, 3, 4), bold=(1, 2, 3, 4))
page_setup(ws)

# ================================================================ 数学知识点表
ws = wb.create_sheet("数学知识点表")
headers = ["数学知识点", "年级", "保留题数", "选做题数", "剔除题数", "典型题号"]
widths = [26, 9, 9, 9, 9, 44]
row_i = write_table(ws, headers, widths)

topic_stat = OrderedDict()
for r0 in active:
    for t in (r0["topics"] or ["（未标注）"]):
        st = topic_stat.setdefault(t, {"保留": 0, "选做": 0, "剔除": 0, "g": r0["grade"], "ids": []})
        st[r0["verdict"]] += 1
        if r0["verdict"] != "剔除" and len(st["ids"]) < 5:
            st["ids"].append(r0["id"])

GRADE_ORDER = {"3上": 1, "3下": 2, "4上": 3, "4下": 4, "5上": 5, "5下": 6,
               "6上": 7, "6下": 8, "初中": 9, "不涉及": 0, "—": 0}
for t, st in sorted(topic_stat.items(),
                    key=lambda kv: (-(kv[1]["保留"] + kv[1]["选做"]), GRADE_ORDER.get(kv[1]["g"], 99), kv[0])):
    if st["保留"] + st["选做"] + st["剔除"] < 2:
        continue
    values = [t, grade_text(st["g"]), st["保留"], st["选做"], st["剔除"], "、".join(st["ids"])]
    fills = {}
    if st["剔除"] and not (st["保留"] + st["选做"]):
        fills = {i: "FBE2E2" for i in range(1, 7)}
    put_row(ws, row_i, values, widths, fills=fills, center=(2, 3, 4, 5), wrap=(1, 6))
    row_i += 1
page_setup(ws)

xlsx_path = os.path.join(OUT_DIR, "Python题单-三四年级适龄版-精筛.xlsx")
wb.save(xlsx_path)

# ================================================================ Markdown
md = []
md.append("# Python 课程题单（三四年级适龄版 · 精筛）\n")
md.append("> 来源：洛谷《信息学奥赛一本通》第一部分 第 1~7 章，176 条题单记录 / 171 道不重复题。  ")
md.append("> 口径：人教版数学，四年级下册为上限；逐题读题干判定，只判「要不要理解某个数学概念」，计算交给程序。  ")
md.append("> 结果：保留 %d 道、选做 %d 道、剔除 %d 道，13 个模块合计 %.1f 课时。\n"
          % (n_keep, n_opt, len(excluded), total_hours))

md.append("## 一、13 个模块（约 %d 次课）\n" % round(total_hours / 1.25))
md.append("| 模块 | 名称 | 内容分类 | 课时 | 题数 |")
md.append("|---|---|---|---|---|")
for m in MODULE_ORDER:
    md.append("| %s | %s | %s | %.1f | %d |" % (m, MODULE_NAME[m], CONTENT[m], HOURS[m], mod_count[m]))
md.append("")

md.append("## 二、逐模块：讲什么、做哪些题\n")
for m in MODULE_ORDER:
    lst = by_mod[m]
    md.append("### %s %s（%.1f 课时，%d 题）\n" % (m, MODULE_NAME[m], HOURS[m], len(lst)))
    md.append("**理论讲解要点**：%s\n" % THEORY[m])
    md.append("**过关标准**：%s\n" % STANDARD[m])
    md.append("| # | 题号 | 题目 | 章节 | 知识点 | 数学知识点（年级） | 难度 | 建议 |")
    md.append("|---|---|---|---|---|---|---|---|")
    for k, rr in enumerate(lst, start=1):
        advice = "选做" if rr["verdict"] == "选做" else rr["advice"]
        gt = grade_text(rr["grade"])
        suffix = "" if gt == "不涉及" else "（%s）" % gt
        md.append("| %d | %s | %s | %s | %s | %s%s | %s | %s |" % (
            k, rr["id"], rr["name"].replace("|", "/"), rr["sec"].replace("|", "/"),
            rr["kp"].replace("|", "/"), fmt_topics(rr["topics"]), suffix,
            "★" * rr["stars"], advice))
    md.append("")

md.append("## 三、被剔除的 %d 道题：卡在哪块数学\n" % len(excluded))
md.append("| 题号 | 题目 | 章节 | 数学知识点 | 年级 | 什么时候回来做 |")
md.append("|---|---|---|---|---|---|")
for r0 in excluded_sorted:
    md.append("| %s | %s | %s | %s | %s | %s |" % (
        r0["id"], r0["name"].replace("|", "/"), r0["sec"].replace("|", "/"),
        fmt_topics(r0["topics"]), grade_text(r0["grade"]), WHEN.get(r0["grade"], "—")))
md.append("")
md.append("**逐条理由见 Excel「剔除清单」与「全题目判定」两个工作表。**\n")

md.append("## 四、排课建议\n")
md.append("1. 一次课 60~75 分钟：理论 15 分钟 + 一起写 1 道 + 独立 1~2 道 + 讲评 10 分钟。")
md.append("2. 前两个模块允许「改代码」而不是「从零写」：改数字、改文字、改条件，先建立因果感。")
md.append("3. 每次只引入一个新语法，其余时间用旧语法做题；新语法第一次出现必须用「精讲」题示范。")
md.append("4. 每个模块结束用 1 道「必做」题限时独立完成，作为过关检验。")
md.append("5. 被剔除的第 6 章质数题，等五年级下册学完「因数与倍数」可以整批回来做，不用重学语法。")
md.append("")

md_path = os.path.join(OUT_DIR, "Python课程教学大纲-三四年级-精筛.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md))

txt_path = os.path.join(OUT_DIR, "适龄刷题顺序-纯题号.txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(r["id"] for r in ordered) + "\n")

print("OK")
print("xlsx:", xlsx_path)
print("md  :", md_path)
print("txt :", txt_path)
print("modules:", dict(mod_count))
print("hours:", total_hours)
