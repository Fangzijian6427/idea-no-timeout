# -*- coding: utf-8 -*-
"""校验 output/Python课程/三四年级大纲v2/ 下的三份产出。"""

import glob
import json
import os
import sys
from collections import Counter

from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "Python课程", "三四年级大纲v2")
XLSX = os.path.join(OUT, "Python题单-三四年级适龄版-精筛.xlsx")
MD = os.path.join(OUT, "Python课程教学大纲-三四年级-精筛.md")
TXT = os.path.join(OUT, "适龄刷题顺序-纯题号.txt")

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


wb = load_workbook(XLSX)
sheets = wb.sheetnames
check(sheets == ["使用说明", "刷题顺序", "章节总览", "全题目判定", "剔除清单", "课程大纲", "数学知识点表"],
      "sheet 名不符: %s" % sheets)

ws = wb["刷题顺序"]
hdr = [c.value for c in ws[1]]
check(len(hdr) == 14, "刷题顺序列数 %d" % len(hdr))
rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
rows = [r for r in rows if r[0] is not None]
check(len(rows) == 129, "刷题顺序行数 %d" % len(rows))
check([r[0] for r in rows] == list(range(1, len(rows) + 1)), "序号不连续")

mods = [r[2] for r in rows]
order = ["N%02d" % i for i in range(1, 14)]
check(mods == sorted(mods), "模块非单调")
seen = []
for m in mods:
    if not seen or seen[-1] != m:
        seen.append(m)
check(seen == order, "模块序列 %s" % seen)

ids = [r[5] for r in rows]
check(len(set(ids)) == len(ids), "刷题顺序有重复题号")

# 逐行非空检查
for r in rows:
    for idx in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12):
        check(r[idx] not in (None, ""), "第 %s 行第 %d 列为空" % (r[0], idx + 1))

# 全题目判定
ws = wb["全题目判定"]
all_rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
all_rows = [r for r in all_rows if r[3] is not None]
check(len(all_rows) == 176, "全题目判定行数 %d" % len(all_rows))
verd = Counter(r[6] for r in all_rows)
check(verd["保留"] + verd["选做"] == 129, "保留+选做 %s" % verd)
check(verd["剔除"] == 42, "剔除 %d" % verd["剔除"])
check(verd["跳过"] == 5, "跳过 %d" % verd["跳过"])
check(sum(verd.values()) == 176, "判定总数 %d" % sum(verd.values()))

# 口径一致性：保留/选做不得落在 5 年级以上
OK_GRADES = {"3上", "3下", "4上", "4下", "不涉及"}
bad = [(r[3], r[8]) for r in all_rows if r[6] in ("保留",) and r[8] not in OK_GRADES]
check(not bad, "保留题年级超限: %s" % bad[:5])
bad2 = [(r[3], r[8]) for r in all_rows if r[6] == "剔除" and r[8] in OK_GRADES]
check(not bad2, "剔除题年级过低: %s" % bad2[:5])

# 剔除清单
ws = wb["剔除清单"]
ex = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
ex = [r for r in ex if r[0] is not None]
check(len(ex) == 42, "剔除清单行数 %d" % len(ex))
check({r[0] for r in ex} == {r[3] for r in all_rows if r[6] == "剔除"}, "剔除清单与判定表不一致")

# 章节总览
ws = wb["章节总览"]
ch = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
ch = [r for r in ch if r[0] is not None]
data_rows = [r for r in ch if r[0] != "合计"]
check(sum(r[2] for r in data_rows) == 171, "章节总览题数 %d" % sum(r[2] for r in data_rows))
check(sum(r[3] for r in data_rows) == 116 and sum(r[4] for r in data_rows) == 13
      and sum(r[5] for r in data_rows) == 42, "章节总览判定合计不符")

# 课程大纲
ws = wb["课程大纲"]
co = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
co = [r for r in co if r[0] is not None]
mods_co = [r[0] for r in co if str(r[0]).startswith("N")]
check(mods_co == order, "课程大纲模块 %s" % mods_co)
hours = sum(r[2] for r in co if str(r[0]).startswith("N"))
check(abs(hours - 39.0) < 1e-6, "课时合计 %s" % hours)
check(sum(r[3] for r in co if str(r[0]).startswith("N")) == 129, "大纲题数合计")

# md / txt
md = open(MD, encoding="utf-8").read()
check(md.count("### N") == 13, "md 模块数 %d" % md.count("### N"))
check("$" not in md, "md 含 $ 标记")
txt_ids = [x.strip() for x in open(TXT, encoding="utf-8") if x.strip()]
check(len(txt_ids) == 129 and len(set(txt_ids)) == 129, "txt 题号 %d" % len(txt_ids))
check(txt_ids == ids, "txt 与刷题顺序顺序不一致")

print("sheets:", sheets)
print("刷题顺序:", len(rows), "全题目:", len(all_rows), "剔除:", len(ex), "课时:", hours)
print("判定:", dict(verd))
print("模块题数:", dict(Counter(mods)))
if fails:
    print("\nFAILED %d 项:" % len(fails))
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("\nALL CHECKS PASSED")
