# -*- coding: utf-8 -*-
"""校验生成结果：重新打开 xlsx / md / txt，核对结构与关键数据。"""

import os
import sys

from openpyxl import load_workbook

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "output", "Python课程")
XLSX = os.path.join(OUT, "Python题单-知识点标注与教学排序.xlsx")
MD = os.path.join(OUT, "Python课程教学大纲.md")
TXT = os.path.join(OUT, "刷题顺序-纯题号.txt")

wb = load_workbook(XLSX)
print("sheets:", wb.sheetnames)
assert wb.sheetnames == ["使用说明", "刷题顺序", "按章节对照", "课程大纲", "知识点阶梯"]

ws = wb["刷题顺序"]
print("刷题顺序 dims:", ws.max_row, "x", ws.max_column)
header = [c.value for c in ws[1]]
print("header:", header)
assert header[:5] == ["序号", "阶段", "模块", "题号", "题目"]

ids = [ws.cell(row=r, column=4).value for r in range(2, ws.max_row + 1)]
advice = [ws.cell(row=r, column=9).value for r in range(2, ws.max_row + 1)]
print("rows:", len(ids), "unique:", len(set(ids)))
assert len(ids) == 176 and len(set(ids)) == 171
assert advice.count("跳过") == 5
assert all(ws.cell(row=r, column=1).value == r - 1 for r in range(2, ws.max_row + 1)), "序号不连续"

# 模块顺序单调不减
order = [ws.cell(row=r, column=3).value for r in range(2, ws.max_row + 1)]
mods = []
for m in order:
    if not mods or mods[-1] != m:
        mods.append(m)
print("module order:", mods)
assert mods == ["M%02d" % i for i in range(1, 16)], "模块不是 M01→M15 顺序"

# 每道题的 6 个标注列都不能为空
for r in range(2, ws.max_row + 1):
    for c in (4, 5, 6, 7, 8, 9, 10):
        v = ws.cell(row=r, column=c).value
        assert v not in (None, ""), f"第 {r} 行第 {c} 列为空"
    assert ws.cell(row=r, column=8).value and set(ws.cell(row=r, column=8).value) == {"★"}

ws2 = wb["按章节对照"]
print("按章节对照 dims:", ws2.max_row, "x", ws2.max_column)
chapters = [ws2.cell(row=r, column=1).value for r in range(2, ws2.max_row + 1)]
from collections import Counter  # noqa: E402

print("chapter counts:", Counter(chapters))
assert ws2.max_row - 1 == 176

ws3 = wb["课程大纲"]
print("课程大纲 dims:", ws3.max_row, "x", ws3.max_column)
hours = [ws3.cell(row=r, column=3).value for r in range(2, ws3.max_row)]
print("modules:", len(hours), "hours:", hours, "sum:", sum(hours))

ws4 = wb["知识点阶梯"]
print("知识点阶梯 dims:", ws4.max_row, "x", ws4.max_column)
ability = [ws4.cell(row=r, column=4).value for r in range(2, 17)]
assert len([a for a in ability if a]) == 15

# md
with open(MD, encoding="utf-8") as f:
    md = f.read()
print("md chars:", len(md), "modules in md:", md.count("### L"))
assert md.count("### L") == 15
assert "**精讲例题**" in md and "**过关标准**" in md
assert "$" not in md, "md 里不应出现 $ 数学标记"

# txt
with open(TXT, encoding="utf-8") as f:
    txt_ids = [line.strip() for line in f if line.strip()]
print("txt ids:", len(txt_ids), "unique:", len(set(txt_ids)))
assert len(txt_ids) == 171
assert txt_ids == [i for i, a in zip(ids, advice) if a != "跳过"]

print("\nALL CHECKS PASSED")
