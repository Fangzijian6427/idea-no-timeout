# OI Coach v2

信息学竞赛（OI）辅导技能包。加载 `SKILL.md` 后，模型以竞赛教练身份工作：讲题、诊断代码、规划训练路径、生成 OJ 测试数据，并按需加载知识点、算法模板、易错点与题库数据。

当前版本 **2.4.8**（最后更新 2026-12-08）。

## 快速开始

1. 将本目录作为技能包加载，入口是 [SKILL.md](SKILL.md)。文件头部的 `name` / `description` 供技能加载器解析，`module` / `version` 供维护使用。
2. 主文件只保留工作原则与调度规则；具体任务按主文件「文件索引」表跳转到对应规范文件。
3. 需要知识背景时读 `core/knowledge/`，需要可提交代码时读 `core/templates/`，需要题库时查 `data/`。

## 目录结构

```text
oi-coach-v2/
├── SKILL.md                 技能主文件（入口）
├── CHANGELOG.md             版本记录
├── README.md                本文件
├── core/
│   ├── knowledge/           知识点体系 L0~L6 + 跨级补充
│   ├── templates/           57 个算法模板，按类别分文件
│   └── mistakes/            高频错误分类汇总
├── guide/                   专项规范（题解模板、审查清单、OJ 数据流程、学习路径、比赛、教材、提取、笔记、数据踩坑）
├── tools/                   测试数据生成规范、题库校验脚本、课程与题单生成脚本
├── data/                    洛谷题库与标签映射
    └── output/                  技能包之外的本地任务产出（不纳入版本库）
    ├── 00-请勿删除-qilu-review-2026/   2026 山东创客赛后复盘 PDF（受保护完整项目）
    ├── CSP-J-2026-题解报告/            HTML/PDF 版与 docx 版两套流水线
    ├── Python课程/                     家长版说明、大纲、题单、M08 课件与讲稿
    ├── 学习规划报告/                   学习规划报告与自检数据
    ├── 洛谷题单/                       题单生成结果
    ├── 测试数据/                       四题合集与泉脉千年 OJ 数据
    └── _archive/                       旧版与历史流水线，只读存档
```

## 文件说明

### 主文件

| 文件 | 作用 |
|---|---|
| [SKILL.md](SKILL.md) | 硬约束（格式 / C++11 编译环境 / 事实与时效）、回答模式、难度分层与 GESP 级别匹配、辅导流程、代码风格、审码流程、文件索引 |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录，含 2.0.0 的大文件拆分说明 |

### 知识点（core/knowledge）

| 文件 | 层级 | 内容 |
|---|---|---|
| [L0-basics.md](core/knowledge/L0-basics.md) | 入门前 | C++ 程序结构、数据类型、输入输出、数学函数 |
| [L1-entry.md](core/knowledge/L1-entry.md) | 入门 | 语法、模拟、枚举、排序、二分、高精度 |
| [L2-popularization.md](core/knowledge/L2-popularization.md) | 普及 | 前缀和差分、贪心、递推、DFS/BFS、基础 DP、单调结构、双指针、位运算 |
| [L3-improvement.md](core/knowledge/L3-improvement.md) | 提高 | STL、图论基础、树上遍历、并查集、背包、哈希、离散化、双连通、差分约束 |
| [L4-provincial.md](core/knowledge/L4-provincial.md) | 提高进阶 | 线段树、树状数组、数论、DP 进阶、搜索优化、ST 表、分块、悬线法、树哈希 |
| [L5-NOI.md](core/knowledge/L5-NOI.md) | 省选 | 网络流、高级数据结构、数学进阶、字符串算法、CDQ、整体二分、虚树 |
| [L6-advanced.md](core/knowledge/L6-advanced.md) | 国赛 | 高级数学、高级数据结构、综合应用、高级字符串、高级图论与树论 |
| [S-ccf-supplement.md](core/knowledge/S-ccf-supplement.md) | 跨级补充 | CCF 教材中的链表、哈夫曼、BST、堆、二分图、哈希表、排序、树的性质、关键路径、指针 |

知识点文件只放「识别特征 + 核心概念 + 推荐练习」，实现统一在模板库，条目内用链接交叉引用。

### 算法模板（core/templates）

| 文件 | 内容 |
|---|---|
| [README.md](core/templates/README.md) | 57 个模板的索引（含难度标注），编号全库唯一 |
| [common.md](core/templates/common.md) | 通用头文件与宏定义（唯一来源） |
| [data-structure.md](core/templates/data-structure.md) | 并查集、线段树、树状数组、单调栈/队列、ST 表、Treap、主席树、分块、链表、堆、哈希表、基数排序 |
| [graph.md](core/templates/graph.md) | 最短路、生成树、LCA、Tarjan、Dinic、匈牙利、双连通、差分约束、虚树、点分治 |
| [dp.md](core/templates/dp.md) | 悬线法、背包（0-1/完全/多重）、区间 DP、树形 DP 与换根、状压 DP（TSP）、数位 DP |
| [math.md](core/templates/math.md) | 快速幂与逆元、欧拉筛、扩欧、高精度、矩阵快速幂、线性基、NTT、CRT、高斯消元、三分 |
| [string.md](core/templates/string.md) | 字符串哈希、KMP、Trie、manacher、AC 自动机、树哈希、SA、SAM、PAM、Z 函数 |
| [geometry.md](core/templates/geometry.md) | 莫队、计算几何基础、CDQ、整体二分、扫描线 |

每个模板标注时间复杂度与空间复杂度，多数模板在代码内附最小测试用例；难度标注见模板索引。

### 错误汇总（core/mistakes）

| 文件 | 内容 |
|---|---|
| [syntax.md](core/mistakes/syntax.md) | 数据类型与溢出、数组与下标、初始化、输入输出、逻辑错误、CCF 教材补充 |
| [algorithm.md](core/mistakes/algorithm.md) | 最短路、并查集、线段树、哈希冲突、树上问题 |
| [contest.md](core/mistakes/contest.md) | 提交前检查清单、RE/TLE/WA 常见原因 |

三个文件共用一套八类编号（一~八），跨文件连续。

### 专项规范（guide）

| 文件 | 用途 |
|---|---|
| [learning-path.md](guide/learning-path.md) | 从零基础到国赛的阶段规划与训练计划 |
| [contest-guide.md](guide/contest-guide.md) | 时间分配、部分分策略、对拍、考场技巧 |
| [contest-info.md](guide/contest-info.md) | CSP-J/S、NOIP、省选、NOI、APIO/IOI 的赛制信息 |
| [ccf-textbooks.md](guide/ccf-textbooks.md) | CCF 官方教材分册定位、考纲标注、竞赛环境 |
| [note-template.md](guide/note-template.md) | 教学笔记九节模板 |
| [text-extraction.md](guide/text-extraction.md) | 图片/PDF/扫描件的严格提取规则 |
| [pdf-extraction.md](guide/pdf-extraction.md) | PDF 教材按页码批量提取流程 |
| [test-data-pitfalls.md](guide/test-data-pitfalls.md) | OJ 数据实战坑位、命题卡点、故障诊断 |
| [solution-templates.md](guide/solution-templates.md) | 题解模板语言索引：按 C++ / Python 跳转到对应模板，不混用 |
| [solution-templates-cpp.md](guide/solution-templates-cpp.md) | C++ 题解模板：六节正文（含复杂度分析）与使用说明 |
| [solution-templates-python.md](guide/solution-templates-python.md) | Python 题解模板：五节正文（不写复杂度）与使用说明 |
| [solution-self-check.md](guide/solution-self-check.md) | 题解交稿前自检：题意对齐、样例由代码算出、小数据对拍、级别与范围 |
| [code-review-checklist.md](guide/code-review-checklist.md) | C++ 与 Python 的代码审查清单 |
| [oj-test-data.md](guide/oj-test-data.md) | OJ 测试数据打包流程：定语言、生成 10 组、ZIP 交付、排查经验 |

### 工具与数据

| 文件 | 内容 |
|---|---|
| [tools/test-gen-guide.md](tools/test-gen-guide.md) | 测试数据生成规范：语言判定、数据分层、文件格式、ZIP 交付 |
| [tools/validate-data.py](tools/validate-data.py) | 题库数据校验脚本：CSV 与 JSON 一致性、字段格式、层级与标签映射 |
| [data/luogu-problems.csv](data/luogu-problems.csv) | 178 道洛谷题目（知识点、难度、标签、时限、内存、通过率、前置层级） |
| [data/problems.json](data/problems.json) | 同上的结构化版本，便于程序查询 |
| [data/tags-mapping.json](data/tags-mapping.json) | 算法标签到知识点层级的映射 |

### 任务产出（output，本地目录不上传）

`output/` 不属于技能内容，也不纳入版本库；技能包加载、`validate-data.py` 校验都只依赖根目录的 `SKILL.md`、`core/`、`guide/`、`tools/`、`data/`。本地新增产出时在 `output/` 下按项目建文件夹，并在 `output/README.md` 登记；可再生成的缓存与预览不要提交回项目根目录。

## 维护约定

### 新增内容

1. **新增知识点**：写进对应 `L*.md`，格式为「识别特征 / 核心概念 / 推荐练习」；有完整实现就放进 `core/templates/`，正文只留链接。
2. **新增模板**：编号取当前最大值 + 1，放进对应类别文件，标注时间与空间复杂度；同步更新 `core/templates/README.md` 索引。
3. **新增题目**：同步更新 `data/luogu-problems.csv`、`data/problems.json`，必要时补 `tags-mapping.json`。
4. **新增规范**：放在 `guide/`（面向任务）或 `tools/`（面向产出），并在 `SKILL.md`「文件索引」表登记。

### 校验

- 题库改动后运行 `python tools/validate-data.py`，退出码非 0 即视为不合格；它会检查 CSV 与 JSON 是否漂移、字段格式、前置层级与标签映射。
- 内部链接必须可解析：文件名与锚点都要存在。
- 除根目录 `README.md` 外，每个 `.md` 都要有 frontmatter（`module` / `version` / `last_updated` / `topics`）。`SKILL.md` 额外承载技能身份字段 `name` / `description` / `license`，这些字段必须与维护字段写在**同一个** frontmatter 块内（加载器只解析文件头第一段 `---` 块），不要另起第二段。
- 数学表达用纯文本（`O(n log n)`、`n ^ 2`），不写渲染型公式标记。
- 文件统一 UTF-8 无 BOM、LF 换行、末尾留一个换行。

### 版本

- 只改内容不动结构：修订 `last_updated`。
- 结构调整、拆分合并、删除文件：在 `CHANGELOG.md` 记一条，并同步各文件 frontmatter 的 `version`。

## 许可

Proprietary。内部教学使用，未授权不得分发。
