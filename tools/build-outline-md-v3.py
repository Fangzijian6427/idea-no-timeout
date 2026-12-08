# -*- coding: utf-8 -*-
"""生成精简版教学大纲（只输出 Markdown）。

相对 v2 的调整：
  1. 去掉 B2095 白细胞计数；
  2. 去掉整个「二维列表」模块（N10，9 题）；
  3. 不再出现 N01~N13 这类模块编号，改用 1..12 的顺序号 + 名称；
  4. 全文不出现课时数字（模块标题、总览表、排课建议都不提课时）；
  5. 题目表去掉「建议」列。

读 v2 的工作簿，只写一个 md。
"""
import re
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "output" / "Python课程" / "三四年级大纲v2" / "Python题单-三四年级适龄版-精筛.xlsx"
OUT_DIR = ROOT / "output" / "Python课程" / "三四年级大纲v3"
OUT_MD = OUT_DIR / "Python课程教学大纲-三四年级-12模块-终版.md"

DROP_PIDS = {"B2095", "P1003", "P1540"}
DROP_MODULES = {"N10"}

wb = load_workbook(SRC)

# ---------- 读刷题顺序 ----------
ws = wb["刷题顺序"]
rows = []
for r in ws.iter_rows(min_row=2, values_only=True):
    seq, phase, mod, cls, chap, pid, title, kn, py, math, grade, diff, adv, tip = r
    if mod in DROP_MODULES or pid in DROP_PIDS:
        continue
    rows.append({
        "mod": mod, "cls": cls, "chap": chap, "pid": pid, "title": title,
        "kn": kn, "math": math, "grade": grade, "diff": diff, "adv": adv,
    })

# ---------- 读课程大纲（只用名称/理论要点/过关标准，不取课时） ----------
syl = {}
ws = wb["课程大纲"]
for r in ws.iter_rows(min_row=2, values_only=True):
    mod, name = r[0], r[1]
    theory, std = r[4], r[7]
    if mod in DROP_MODULES:
        continue
    syl[mod] = {"name": name, "theory": theory, "std": std}

# ---------- 按模块分组（保持原顺序） ----------
order = []
groups = {}
for row in rows:
    m = row["mod"]
    if m not in groups:
        groups[m] = []
        order.append(m)
    groups[m].append(row)
order = [m for m in order if m in syl]

total_problems = sum(len(groups[m]) for m in order)


def cell(v):
    if v is None:
        return ""
    return str(v).replace("|", "\\|").replace("\n", " ").strip()


def clean_chap(v):
    """把「第2章第4节 xxx」「第1章 C++语言入门」统一成带空格的写法，并去掉 C++ 字样。"""
    s = cell(v).replace("C++", "")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"第\s*(\d+)\s*章", r"第 \1 章", s)
    s = re.sub(r"第\s*(\d+)\s*节", r"第 \1 节", s)
    return s.strip()


def join_pids(items):
    return "、".join("%s %s" % (it["pid"], it["title"]) for it in items)


lines = []
lines.append("# Python 课程教学大纲（三四年级适龄版 · 12 模块）")
lines.append("")
lines.append("> 来源：洛谷《信息学奥赛一本通》第一部分 第 1~7 章，176 条题单记录 / 171 道不重复题。  ")
lines.append("> 口径：人教版数学，四年级下册为上限；逐题读题干判定，只判「要不要理解某个数学概念」，计算交给程序。  ")
lines.append("> 本版调整：去掉 B2095 白细胞计数、P1003 铺地毯、P1540 机器翻译，去掉整个「二维列表」模块（9 题）；合计 %d 道题、%d 个模块。" % (total_problems, len(order)))
lines.append("")
lines.append("## 一、%d 个模块" % len(order))
lines.append("")
lines.append("| 序号 | 名称 | 内容分类 | 题数 |")
lines.append("|---|---|---|---|")
for i, m in enumerate(order, 1):
    cls_set = []
    for it in groups[m]:
        if it["cls"] not in cls_set:
            cls_set.append(it["cls"])
    lines.append("| %d | %s | %s | %d |" % (i, syl[m]["name"], "、".join(cls_set), len(groups[m])))
lines.append("")
lines.append("## 二、逐模块：讲什么、做哪些题")
lines.append("")

for i, m in enumerate(order, 1):
    g = groups[m]
    lines.append("### %d. %s（%d 题）" % (i, syl[m]["name"], len(g)))
    lines.append("")
    lines.append("**理论讲解要点**：%s" % cell(syl[m]["theory"]))
    lines.append("")
    demo = [it for it in g if it["adv"] == "精讲"]
    prac = [it for it in g if it["adv"] in ("必做", "选做")]
    if demo:
        lines.append("**精讲例题**：%s" % join_pids(demo))
        lines.append("")
    if prac:
        lines.append("**配套练习**：%s" % join_pids(prac))
        lines.append("")
    lines.append("**过关标准**：%s" % cell(syl[m]["std"]))
    lines.append("")
    lines.append("| # | 题号 | 题目 | 章节 | 知识点 | 数学知识点（年级） | 难度 |")
    lines.append("|---|---|---|---|---|---|---|")
    for k, it in enumerate(g, 1):
        math_cell = cell(it["math"])
        if it["grade"] and it["grade"] != "不涉及":
            math_cell = "%s（%s）" % (math_cell, cell(it["grade"]))
        lines.append("| %d | %s | %s | %s | %s | %s | %s |" % (
            k, cell(it["pid"]), cell(it["title"]), clean_chap(it["chap"]), cell(it["kn"]),
            math_cell, cell(it["diff"])))
    lines.append("")

# ---------- 剔除清单 ----------
ws = wb["剔除清单"]
drop_rows = [r for r in ws.iter_rows(min_row=2, values_only=True)]

lines.append("## 三、被剔除的 %d 道题：卡在哪块数学" % len(drop_rows))
lines.append("")
lines.append("| 题号 | 题目 | 章节 | 数学知识点 | 年级 | 什么时候可以回来做 |")
lines.append("|---|---|---|---|---|---|")
for pid, title, chap, sec, math, grade, when, why in drop_rows:
    lines.append("| %s | %s | %s | %s | %s | %s |" % (
        cell(pid), cell(title), clean_chap(sec), cell(math), cell(grade), cell(when)))
lines.append("")
lines.append("> 说明：本版另外去掉了「二维列表」整个模块（9 题，都是保留/选做）以及 B2095 白细胞计数、P1003 铺地毯、P1540 机器翻译，它们不在上面的剔除清单里，是因为**不是数学超纲**，而是暂时不上。")
lines.append("")

# ---------- 排课建议（不出现课时/时长数字） ----------
lines.append("## 四、怎么上课")
lines.append("")
lines.append("1. 一节课分三段：先讲一个新语法，再一起写一道精讲题，剩下时间让孩子独立做题、你巡回答疑。")
lines.append("2. 前两个模块允许「改代码」而不是「从零写」：改数字、改文字、改条件，先建立因果感。")
lines.append("3. 每次只引入一个新语法，其余时间用旧语法做题；新语法第一次出现必须用「精讲」题示范。")
lines.append("4. 每个模块结束用 1 道「必做」题独立完成，作为过关检验。")
lines.append("5. 被剔除的第 6 章质数题，等五年级下册学完「因数与倍数」可以整批回来做，不用重学语法。")
lines.append("6. 二维列表（矩阵）这一块等孩子能熟练写一维列表、并且对「下标」不再犯怵时再补，不影响后续字符串与函数模块。")
lines.append("")

OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text("\n".join(lines), encoding="utf-8")

print("OK", OUT_MD)
print("modules", len(order), "problems", total_problems)
for i, m in enumerate(order, 1):
    print(i, syl[m]["name"], len(groups[m]))
