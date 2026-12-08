# -*- coding: utf-8 -*-
"""校验三四年级适龄版产出。"""

import os
import sys
from collections import Counter

from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "_archive", "python-course-g34")

xlsx = os.path.join(OUT, "Python题单-三四年级适龄版.xlsx")
md = os.path.join(OUT, "Python课程教学大纲-三四年级.md")
txt = os.path.join(OUT, "适龄刷题顺序-纯题号.txt")

problems = []
wb = load_workbook(xlsx)

EXPECT_SHEETS = ["使用说明", "适龄刷题顺序", "课程大纲", "按章节对照", "剔除清单", "数学知识点表"]
assert wb.sheetnames == EXPECT_SHEETS, wb.sheetnames

# ---- 适龄刷题顺序
ws = wb["适龄刷题顺序"]
assert ws.max_column == 12, ws.max_column
rows = list(ws.iter_rows(min_row=2, values_only=True))
assert len(rows) == 129, len(rows)
ids = [r[3] for r in rows]
assert len(set(ids)) == 129, "题号重复"
assert [r[0] for r in rows] == list(range(1, 130)), "序号不连续"
mods = [r[2] for r in rows]
order = []
for m in mods:
    if not order or order[-1] != m:
        order.append(m)
assert order == ["N%02d" % i for i in range(1, 14)], order
for i, r in enumerate(rows, start=1):
    for c in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
        assert r[c - 1] not in (None, ""), f"第 {i} 行第 {c} 列为空"
    assert r[9] in ("★", "★★", "★★★", "★★★★"), r[9]
    assert r[10] in ("精讲", "必做", "选做"), r[10]
    assert r[7] and r[8], (r[3], r[7], r[8])
print("适龄刷题顺序 OK:", len(rows), "题,", len(order), "模块")

# ---- 按章节对照
ws = wb["按章节对照"]
assert ws.max_column == 9
allrows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[2]]
assert len(allrows) == 176, len(allrows)
vc = Counter(r[6] for r in allrows)
assert vc["保留"] == 110 and vc["选做"] == 19 and vc["剔除"] == 42 and vc["跳过"] == 5, vc
kept_ids = {r[2] for r in allrows if r[6] in ("保留", "选做")}
drop_ids = {r[2] for r in allrows if r[6] == "剔除"}
assert kept_ids == set(ids), "适龄清单与对照表不一致"
assert not (kept_ids & drop_ids)
assert len(kept_ids | drop_ids) == 171, len(kept_ids | drop_ids)
chap = Counter(r[0] for r in allrows)
assert len(chap) == 7, chap
print("按章节对照 OK: 176 行,", dict(vc))

# ---- 剔除清单
ws = wb["剔除清单"]
assert ws.max_column == 8
ex = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
assert len(ex) == 42, len(ex)
assert {r[0] for r in ex} == drop_ids
for r in ex:
    assert r[4] and r[5] and r[6] and r[7], r
    assert r[5] not in ("—", "1上~4上"), r
print("剔除清单 OK: 42 题")

# ---- 课程大纲
ws = wb["课程大纲"]
assert ws.max_column == 7
mod_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] and r[0].startswith("N")]
assert len(mod_rows) == 13, len(mod_rows)
hours = sum(r[2] for r in mod_rows)
assert abs(hours - 37.5) < 1e-9, hours
assert len({r[0] for r in mod_rows}) == 13
for r in mod_rows:
    assert r[3] and r[4] and r[5] and r[6], r
print("课程大纲 OK: 13 模块,", hours, "课时")

# ---- 数学知识点表
ws = wb["数学知识点表"]
assert ws.max_column == 6
topics = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
assert len(topics) == len({t[0] for t in topics})
ok = sum(r[3] for r in topics)
bad = sum(r[4] for r in topics)
assert ok == 129 and bad == 42, (ok, bad)
print("数学知识点表 OK:", len(topics), "个知识点, 适龄", ok, "剔除", bad)

# ---- md
text = open(md, encoding="utf-8").read()
assert text.count("### N") == 13, text.count("### N")
assert "$" not in text
assert "%.1f" not in text and "%d" not in text, "md 里有未格式化的占位符"
assert "剔除" in text
print("md OK:", len(text), "字符")

# ---- txt
lines = [x.strip() for x in open(txt, encoding="utf-8") if x.strip()]
assert len(lines) == 129 and len(set(lines)) == 129, len(lines)
assert set(lines) == set(ids)
print("txt OK:", len(lines), "题号")

print("\nALL CHECKS PASSED")
