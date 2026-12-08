---
module: guide/solution-templates
version: 2.4.8
last_updated: 2026-12-08
topics: ["题解模板", "语言索引"]
---

# 题解模板（按语言索引）

本文件只负责语言选择与跳转，模板正文已按语言拆成两个独立文件，避免 C++ / Python 规则混在一起。

| 语言 | 模板文件 | 适用场景 | 章节数 |
|---|---|---|---|
| C++ | [solution-templates-cpp.md](solution-templates-cpp.md) | 洛谷、CSP/NOIP 等以 C++ 提交的场景 | 六节（含复杂度分析） |
| Python | [solution-templates-python.md](solution-templates-python.md) | 课堂练习、LeetCode、Python 作业、小学与初中入门课 | 五节（不写复杂度） |

## 选模板规则

- 用户说明用 C++（如「C++ 写法」「洛谷提交」「用 cin」）：读 `guide/solution-templates-cpp.md`，只套 C++ 模板。
- 用户说明用 Python（如「Python 写法」「用 input()」）：读 `guide/solution-templates-python.md`，只套 Python 模板。
- 用户没说语言：直接问一句「这道题用 C++ 还是 Python 写？」，不要按题源猜，也不要先给一份再改。
- 一次只套一种语言的模板，不主动混着给两份代码；用户明确要求对比时才给两份。

## 共用自检

交稿前统一过一遍 `guide/solution-self-check.md`：样例答案必须由程序算出，不靠手推。正文只写最终结论，不写「等一下」「我再核对」这类过程话术。

主文件 `SKILL.md` 只保留调用规则，具体模板正文与各自的使用说明都在对应语言文件里。
