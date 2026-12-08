#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 data/ 下的题库数据一致性。

用法：
    python tools/validate-data.py

检查项：
    1. 三个数据文件存在且可解析
    2. CSV 表头与 problems.json 字段一致
    3. 两个文件的条目数与逐条内容一致
    4. 必填字段非空
    5. 难度、前置层级、时限、内存、通过率格式合法
    6. 前置层级对应的知识点文件存在
    7. tags-mapping.json 的映射目标存在
    8. (知识点, 题号) 不重复

有错误时以退出码 1 结束，便于挂到提交前检查。
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
KNOWLEDGE = ROOT / "core" / "knowledge"

CSV_PATH = DATA / "luogu-problems.csv"
JSON_PATH = DATA / "problems.json"
TAGS_PATH = DATA / "tags-mapping.json"

COLUMNS = [
    "知识点", "题号", "题目名称", "难度", "来源", "标签",
    "time_limit", "memory_limit", "ac_rate", "prerequisite",
]
REQUIRED = ["知识点", "题号", "题目名称", "难度", "标签", "time_limit", "memory_limit", "prerequisite"]

RE_DIFF = re.compile(r"^(入门|普及|提高|省选|NOI)")
RE_LEVEL = re.compile(r"^L[0-6]$")
RE_TIME = re.compile(r"^\d+(\.\d+)?s$")
RE_MEM = re.compile(r"^\d+MB$")
RE_AC = re.compile(r"^\d+(\.\d+)?%$")

# 难度与前置层级的常见组合，超出范围只警告，交人工判断
LEVEL_BY_DIFF = {
    "入门": {"L0"},
    "普及-": {"L0", "L1"},
    "普及/提高-": {"L1", "L2"},
    "普及+": {"L2"},
    "普及/提高": {"L2"},
    "提高+": {"L3"},
    "提高+/省选-": {"L3", "L4"},
    "省选/NOI-": {"L4", "L5"},
    "NOI": {"L4", "L5", "L6"},
    "NOI/NOI+/CTSC": {"L5", "L6"},
}

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load():
    if not CSV_PATH.exists():
        err(f"缺少文件：{CSV_PATH.relative_to(ROOT)}")
        return None, None, None
    if not JSON_PATH.exists():
        err(f"缺少文件：{JSON_PATH.relative_to(ROOT)}")
        return None, None, None
    if not TAGS_PATH.exists():
        err(f"缺少文件：{TAGS_PATH.relative_to(ROOT)}")
        return None, None, None

    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            err(f"CSV 表头不符\n  期望：{COLUMNS}\n  实际：{reader.fieldnames}")
        rows = list(reader)

    try:
        problems = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        err(f"problems.json 解析失败：{e}")
        return rows, None, None

    try:
        tags = json.loads(TAGS_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        err(f"tags-mapping.json 解析失败：{e}")
        return rows, problems, None

    return rows, problems, tags


def check_rows(rows, problems):
    if len(rows) != len(problems):
        err(f"条目数不一致：CSV {len(rows)} 行，JSON {len(problems)} 条")

    key_csv = [(r.get("知识点", ""), r.get("题号", "")) for r in rows]
    key_json = [(p.get("知识点", ""), p.get("题号", "")) for p in problems]
    if key_csv != key_json:
        only_csv = [k for k in key_csv if k not in set(key_json)]
        only_json = [k for k in key_json if k not in set(key_csv)]
        if only_csv:
            err(f"仅 CSV 存在：{only_csv[:5]}")
        if only_json:
            err(f"仅 JSON 存在：{only_json[:5]}")
        if not only_csv and not only_json:
            err("CSV 与 JSON 的条目顺序不一致")

    for i, (row, prob) in enumerate(zip(rows, problems), start=2):
        for col in COLUMNS:
            if col not in prob:
                err(f"JSON 第 {i} 条缺少字段 {col}")
            elif str(prob.get(col, "")) != str(row.get(col, "")):
                err(f"第 {i} 行字段不一致：{col} CSV={row.get(col)!r} JSON={prob.get(col)!r}")

        for col in REQUIRED:
            if not str(row.get(col, "")).strip():
                err(f"第 {i} 行 {col} 为空")

        diff = row.get("难度", "")
        if diff and not RE_DIFF.match(diff):
            err(f"第 {i} 行难度不合法：{diff!r}")

        level = row.get("prerequisite", "")
        if level and not RE_LEVEL.match(level):
            err(f"第 {i} 行 prerequisite 不合法：{level!r}")
        elif level and not list(KNOWLEDGE.glob(f"{level}-*.md")):
            err(f"第 {i} 行 prerequisite={level} 找不到对应的知识点文件")
        elif diff in LEVEL_BY_DIFF and level not in LEVEL_BY_DIFF[diff]:
            warn(f"第 {i} 行难度 {diff} 与前置层级 {level} 不常见，请人工确认")

        for col, rx, label in (
            ("time_limit", RE_TIME, "时限"),
            ("memory_limit", RE_MEM, "内存"),
            ("ac_rate", RE_AC, "通过率"),
        ):
            val = row.get(col, "")
            if val and not rx.match(val):
                warn(f"第 {i} 行{label}格式非标准：{val!r}")

    dup = [k for k, v in Counter(key_csv).items() if v > 1]
    if dup:
        err(f"重复条目（知识点, 题号）：{dup[:10]}")


def check_tags(tags):
    if not isinstance(tags, dict):
        err("tags-mapping.json 顶层应为对象")
        return
    stems = {p.stem for p in KNOWLEDGE.glob("*.md")}
    for tag, target in tags.items():
        if not tag.strip():
            err("tags-mapping.json 存在空标签")
        if not isinstance(target, str) or target not in stems:
            err(f"标签 {tag!r} 的映射目标不存在：{target!r}")


def summary(rows):
    diff = Counter(r.get("难度", "") for r in rows)
    level = Counter(r.get("prerequisite", "") for r in rows)
    topics = Counter(r.get("知识点", "") for r in rows)
    print(f"题库条目：{len(rows)}")
    print(f"知识点数：{len(topics)}")
    print("难度分布：" + "，".join(f"{k} {v}" for k, v in diff.most_common()))
    print("前置层级：" + "，".join(f"{k} {v}" for k, v in sorted(level.items())))
    print("题号去重后：" + str(len({r.get('题号', '') for r in rows})) + "（同题可挂多个知识点）")


def main():
    rows, problems, tags = load()
    if rows is None or problems is None:
        report()
        return 1
    check_rows(rows, problems)
    if tags is not None:
        check_tags(tags)
    summary(rows)
    return report()


def report():
    if warnings:
        print(f"\n警告 {len(warnings)} 条：")
        for w in warnings:
            print("  - " + w)
    if errors:
        print(f"\n错误 {len(errors)} 条：")
        for e in errors:
            print("  - " + e)
        print("\n校验未通过")
        return 1
    print("\n校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
