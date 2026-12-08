---
module: tools/test-gen-guide
version: 2.4.8
last_updated: 2026-12-08
topics: ["测试数据", "数据生成", "OJ打包"]
---

# OI 测试数据生成指南

本文档用于正式生成 OJ 比赛题目的测试数据包。目标是保证数据覆盖充分、答案可靠、文件格式规范。

## 适用场景

当用户要求以下内容时，使用本指南：

- 生成正式测试数据包
- 生成 `.in` / `.out` 文件
- 为一道题设计多组测试点
- 打包测试数据供比赛、作业或评测使用
- 检查已有测试数据是否合理

如果用户只是临时问"举几个样例"或"这个边界怎么测"，可以直接给少量小样例，但要说明这不是完整测试包。

## 语言识别（重要）

生成测试数据前，**必须先确定题目语言**。语言决定了标准程序用什么写，以及输出格式注意事项。

### 识别优先级（从高到低）

1. **用户明确指定**：用户在对话中说了"用 Python""C++ 题"等，直接用指定语言
2. **题目描述明确**：题面写了"请使用 Python""C/C++ 实现"等，按题面要求
3. **题源推断**：
   - 洛谷/Codeforces/AtCoder/NOI/CSP → **C++**
   - LeetCode/Luogu Python 题单/蓝桥杯 Python 组 → **Python**
4. **题目特征推断**（当以上都不明确时）：

| 特征 | 倾向 C++ | 倾向 Python |
|------|---------|------------|
| 数据范围 | n ≤ 10 ^ 7，时限 1s | n ≤ 10 ^ 5，时限 2~5s |
| 输入格式 | 多组数据、快速 I/O | 简单输入、无性能要求 |
| 题目来源 | OJ 竞赛题 | 课堂作业、入门练习 |
| 关键词 | "CSP""NOIP""OI""ACM" | "Python""作业""入门""基础" |
| 大数处理 | 需要手写高精度 | 天然支持大整数 |
| 输出精度 | `%.2f` 等格式化输出 | `print("%.2f" % x)` |

### 仍无法确定时

**直接问用户**："这道题需要用 C++ 还是 Python 生成测试数据？" 不要猜测。

### 语言对测试数据的影响

- `.in` / `.out` 文件本身是纯文本，与语言无关
- **标准程序**必须用题目要求的语言编写
- Python 标准程序注意：浮点输出可能与 C++ 不同（如 `1e-9` vs `0.000000001`）
- 如果题目没限制语言，默认用 C++ 写标程（C++ 输出格式更可控）

## 总流程

正式生成测试数据包时，按这个顺序做：

1. 读懂题意、输入输出格式和数据范围。
2. 写一份正确的标准程序。
3. 设计测试点分层。
4. 用程序生成 `.in` 文件。
5. 用标准程序计算所有 `.out` 文件。
6. 手动验证 2-3 个小测试点。
7. 检查文件格式。
8. 如用户需要文件交付，打包成 ZIP。

不要手算正式测试点答案。小数据可以手动验算，但正式 `.out` 必须由标程生成。

## 标准程序要求

标准程序要优先保证正确性。

### 通用要求

- 对边界输入做明确处理。
- 不依赖未初始化变量。
- 不使用随机或不稳定行为。
- 对容易写错的数学公式，尽量用清晰函数封装。

如果题目较难，建议写两份程序：

- 暴力程序：用于小范围对拍。
- 标准程序：用于正式生成答案。

### C++ 标准程序

- 使用足够安全的数据类型，例如 `long long`。
- 注意 `printf` 格式化输出精度（如 `%.2f`、`%lld`）。
- 多组数据时注意清空数组和全局变量。

### Python 标准程序

- 输入用 `input()` 逐行读取；数据量特别大时，改用 C++ 写标程，或调小单点规模。
- 浮点输出注意格式：Python 的 `print(x)` 可能输出 `1e-9` 而 C++ 输出 `0.000000001`。
  - 如果题目对输出格式有严格要求，使用 `print("%.10f" % x)` 控制精度，不用 f-string。
- 大整数天然支持，不需要特殊处理。
- 递归深度：Python 默认约 1000 层，深搜标程尽量用循环模拟。
- 标程运行较慢时，数据生成器仍可用 C++ 编写（`.in` 文件与语言无关）。

## 测试点设计

一组好的测试数据通常包含：

- 样例点：题面给出的样例。
- 最小边界：最小 `n`、最小值、空结构或单元素结构。
- 最大边界：接近数据上限，卡复杂度或数据类型。
- 特殊结构：全相同、全递增、全递减、全 0、全 1、极端图形、链、星、完全图等。
- 常规随机：中等规模，覆盖普通情况。
- 构造数据：针对常见错误做卡点，例如 off-by-one、溢出、贪心反例、未清空多测。

每道题建议 8-12 组测试点。正式比赛题可以更多，并按难度分层。

## 文件规范

默认文件命名：

```text
test1.in
test1.out
test2.in
test2.out
...
```

格式要求：

- 纯文本。
- 行末不要有多余空格。
- 文件最后保留换行。
- 输入必须满足题目数据范围。
- 输出必须严格符合题目格式。

如果用户或评测系统要求其他命名，例如 `1.in`、`1.ans`，按用户要求处理。

## 验证清单

交付前必须检查：

- 是否写了标程。
- 所有 `.out` 是否由标程生成。
- 是否包含题面样例。
- 是否覆盖最小和最大边界。
- 是否覆盖典型特殊情况。
- 是否至少手动验算了 2-3 个小测试点。
- 是否使用了正确数据类型，尤其是乘法、计数、前缀和、组合数。
- 文件名、换行、空格是否规范。
- 如打包 ZIP，压缩包结构是否清楚。

## 常见错误案例

> 真实交付中反复踩到的坑（体积截断、命名排序、OJ 侧配对错误等）另见 [guide/test-data-pitfalls.md](../guide/test-data-pitfalls.md)。

### 排名类题目

排名类题目容易混淆并列排名、实时排名、稠密排名等规则。正式答案必须用程序按题意逐步模拟，不要手算。

### 数学公式题

计数公式容易在整除、上下界、取整方向上出错。建议写 `count(x)` 计算 `1..x` 的答案，再用 `count(B) - count(A - 1)` 得区间答案。

### 大数范围题

涉及乘法、面积、方案数、区间数量时，优先检查是否超过 `int`。不确定时使用 `long long`。

### 多组数据题

多测题特别容易忘记清空数组、图、队列、标记和答案变量。测试点里应包含多组数据连续触发的情况。

### 区间/时间段计算题

涉及时间区间、线段覆盖、浮桥开启等题目，生成答案时容易犯以下错误：

**错误做法**：
```python
# 错误：直接累加固定长度 d
if t[i] >= cur_end:  # 边界条件也错了
    ans += d         # 应该加实际区间长度
```

**正确做法**：
```python
# 正确：记录区间起点，累加实际长度
cur_start = t[0]
cur_end = t[0] + d
for i in range(1, n):
    if t[i] < cur_end:      # 延续当前区间
        cur_end = max(cur_end, t[i] + d)
    else:                    # 结算上一区间
        ans += cur_end - cur_start  # 实际长度
        cur_start = t[i]
        cur_end = t[i] + d
ans += cur_end - cur_start   # 最后一段
```

**关键点**：
- 用 `<` 而不是 `<=` 判断区间延续（等于时前一段刚好结束）
- 结算时加 `cur_end - cur_start`，不是固定的 `d`
- 最后要单独处理最后一段

## 输出建议

给用户交付时，简要说明：

- 生成了多少组测试点。
- 每组测试点覆盖什么情况。
- 标程使用了什么核心方法。
- 是否已手动核验小数据。
- 文件或 ZIP 的位置。

## Encoding Pitfall: UTF-8 BOM

When generating OJ `.in` / `.out` files on Windows, always write plain UTF-8 without BOM
or ASCII-compatible text.

Do not use `Set-Content -Encoding UTF8` in Windows PowerShell 5.x for OJ test data.
It writes a UTF-8 BOM (`EF BB BF`) at the beginning of the file. Some C++ programs using
`cin >> n` may fail to read the first integer when the input starts with BOM bytes, which can
make every test point look wrong even when the data and answers are correct.

Preferred PowerShell pattern:

```powershell
$enc = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($path, $text, $enc)
```

Before packaging a ZIP for OJ submission, verify at least one input file starts with the
expected visible bytes instead of BOM bytes:

```powershell
$bytes = [System.IO.File]::ReadAllBytes($path)
$bytes[0..([Math]::Min(2, $bytes.Length - 1))]
```

If the first three bytes are `239 187 191`, rewrite the file without BOM before delivery.

## Default Delivery Mode for C++ Problems

When the user provides a C++ competitive-programming problem and asks for OJ test points,
test data, or packaged files, the default final deliverable is a ZIP archive containing
separate input/output files:

```text
test1.in
test1.out
...
test10.in
test10.out
```

Use 10 test points unless the user requests another count. Answers must be generated or
verified by a reliable method, not guessed from inspection. After packaging, check that the
archive contains the expected number of files and that the generated text files are UTF-8
without BOM.

Do not include solution code, explanations, or extra documents in the archive unless the
user explicitly asks for them.

## Statement and Sample Conflicts

If a sample output appears to conflict with the problem statement rules, do not silently
"fix" the original problem. For OJ test-data packaging, preserve the sample behavior and
the target judge's expected output when visible. If the convention is still uncertain,
exclude the disputed value from custom tests or ask which convention the OJ uses. The goal
is to match the user's original problem/judge, not to rewrite the statement.
