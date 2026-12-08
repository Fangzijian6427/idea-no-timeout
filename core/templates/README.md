---
module: core/templates/index
version: 2.4.8
last_updated: 2026-12-08
topics: ["模板索引", "算法模板"]
---

# 算法模板索引

57 个模板按类别拆分到 6 个文件，编号全库唯一、跨文件连续（编号是稳定 ID，知识点文件用编号做交叉引用）。所有模板统一依赖 [common.md](common.md) 中的头文件与宏定义。

| 编号 | 模板 | 难度 | 所在文件 |
|:---:|:---|:---:|:---|
| 1 | 并查集 | 普及+ | [data-structure.md#1](data-structure.md#1-并查集) |
| 2 | 线段树（区间加，区间求和） | 提高+ | [data-structure.md#2](data-structure.md#2-线段树区间加区间求和) |
| 3 | 树状数组 | 提高 | [data-structure.md#3](data-structure.md#3-树状数组) |
| 4 | 单调栈 | 普及+ | [data-structure.md#4](data-structure.md#4-单调栈) |
| 5 | 单调队列（滑动窗口最值） | 普及+ | [data-structure.md#5](data-structure.md#5-单调队列滑动窗口最值) |
| 6 | ST 表（O(1) 区间最值） | 提高 | [data-structure.md#6](data-structure.md#6-st-表o1-区间最值) |
| 7 | Dijkstra（堆优化） | 提高 | [graph.md#7](graph.md#7-dijkstra堆优化) |
| 8 | SPFA（检测负环） | 提高 | [graph.md#8](graph.md#8-spfa检测负环) |
| 9 | Kruskal（最小生成树） | 普及+ | [graph.md#9](graph.md#9-kruskal最小生成树) |
| 10 | LCA（倍增） | 提高 | [graph.md#10](graph.md#10-lca倍增) |
| 11 | Tarjan（强连通分量） | 提高+ | [graph.md#11](graph.md#11-tarjan强连通分量) |
| 12 | 字符串哈希 | 普及+ | [string.md#12](string.md#12-字符串哈希) |
| 13 | KMP | 提高 | [string.md#13](string.md#13-kmp) |
| 14 | Trie（字典树） | 普及+ | [string.md#14](string.md#14-trie字典树) |
| 15 | 快速幂 + 逆元 | 普及+ | [math.md#15](math.md#15-快速幂--逆元) |
| 16 | 欧拉筛（线性筛） | 普及+ | [math.md#16](math.md#16-欧拉筛线性筛) |
| 17 | 扩展欧几里得 | 提高 | [math.md#17](math.md#17-扩展欧几里得) |
| 18 | 高精度（加减乘） | 普及 | [math.md#18](math.md#18-高精度加减乘) |
| 19 | 矩阵快速幂 | 提高+ | [math.md#19](math.md#19-矩阵快速幂) |
| 20 | Dinic（最大流） | 省选 | [graph.md#20](graph.md#20-dinic最大流) |
| 21 | 匈牙利算法（二分图匹配） | 提高 | [graph.md#21](graph.md#21-匈牙利算法二分图匹配) |
| 22 | Treap（平衡树） | 省选 | [data-structure.md#22](data-structure.md#22-treap平衡树) |
| 23 | 莫队算法 | 省选 | [geometry.md#23](geometry.md#23-莫队算法) |
| 24 | manacher（最长回文子串） | 提高 | [string.md#24](string.md#24-manacher最长回文子串) |
| 25 | 线性基（异或空间） | 提高+ | [math.md#25](math.md#25-线性基异或空间) |
| 26 | AC 自动机（多模式串匹配） | 提高+ | [string.md#26](string.md#26-ac-自动机多模式串匹配) |
| 27 | 可持久化线段树（主席树） | 省选 | [data-structure.md#27](data-structure.md#27-可持久化线段树主席树) |
| 28 | NTT（快速数论变换） | 省选 | [math.md#28](math.md#28-ntt快速数论变换) |
| 29 | 计算几何基础 | 提高 | [geometry.md#29](geometry.md#29-计算几何基础) |
| 30 | 双连通分量（割点与桥） | 提高 | [graph.md#30](graph.md#30-双连通分量割点与桥) |
| 31 | 差分约束 | 提高 | [graph.md#31](graph.md#31-差分约束) |
| 32 | 分块 | 提高+ | [data-structure.md#32](data-structure.md#32-分块) |
| 33 | 悬线法（最大全 1 子矩阵） | 提高 | [dp.md#33](dp.md#33-悬线法最大全-1-子矩阵) |
| 34 | 树哈希（有根树同构判断） | 提高+ | [string.md#34](string.md#34-树哈希有根树同构判断) |
| 35 | CDQ 分治（三维偏序） | 省选 | [geometry.md#35](geometry.md#35-cdq-分治三维偏序) |
| 36 | 整体二分（静态区间第 k 小） | 省选 | [geometry.md#36](geometry.md#36-整体二分静态区间第-k-小) |
| 37 | 虚树 | 省选 | [graph.md#37](graph.md#37-虚树) |
| 38 | 中国剩余定理（CRT） | 提高 | [math.md#38](math.md#38-中国剩余定理crt) |
| 39 | 后缀数组（SA） | 省选 | [string.md#39](string.md#39-后缀数组sa) |
| 40 | 后缀自动机（SAM） | 省选 | [string.md#40](string.md#40-后缀自动机sam) |
| 41 | 回文树（PAM） | 省选 | [string.md#41](string.md#41-回文树pam) |
| 42 | Z 函数（扩展 KMP） | 提高 | [string.md#42](string.md#42-z-函数扩展-kmp) |
| 43 | 扫描线（矩形面积并） | 提高+ | [geometry.md#43](geometry.md#43-扫描线矩形面积并) |
| 44 | 点分治 | 省选 | [graph.md#44](graph.md#44-点分治) |
| 45 | 链表（数组模拟单链表） | 普及 | [data-structure.md#45](data-structure.md#45-链表数组模拟单链表) |
| 46 | 双向链表（数组模拟） | 普及 | [data-structure.md#46](data-structure.md#46-双向链表数组模拟) |
| 47 | 循环队列（数组模拟） | 普及 | [data-structure.md#47](data-structure.md#47-循环队列数组模拟) |
| 48 | 手写堆（小根堆） | 普及+ | [data-structure.md#48](data-structure.md#48-手写堆小根堆) |
| 49 | 哈希表（开放寻址法） | 提高 | [data-structure.md#49](data-structure.md#49-哈希表开放寻址法) |
| 50 | 基数排序 | 普及+ | [data-structure.md#50](data-structure.md#50-基数排序) |
| 51 | 高斯消元法 | 提高+ | [math.md#51](math.md#51-高斯消元法) |
| 52 | 三分法（求单峰函数极值） | 普及+ | [math.md#52](math.md#52-三分法求单峰函数极值) |
| 53 | 背包问题（0-1 / 完全 / 多重） | 普及+ | [dp.md#53](dp.md#53-背包问题0-1--完全--多重) |
| 54 | 区间 DP（石子合并） | 提高 | [dp.md#54](dp.md#54-区间-dp石子合并) |
| 55 | 树形 DP（最大权独立集 + 换根） | 提高+ | [dp.md#55](dp.md#55-树形-dp最大权独立集--换根) |
| 56 | 状压 DP（TSP） | 提高+ | [dp.md#56](dp.md#56-状压-dptsp) |
| 57 | 数位 DP | 提高+ | [dp.md#57](dp.md#57-数位-dp) |

## 使用建议

- 按题目的数据范围先定复杂度，再挑模板；不要反过来先挑模板再套题。
- 复制模板后先改三处：数组大小、数据类型（是否 `long long`）、下标范围。
- 模板只保证思路和边界处理正确，具体题目的建模仍需自己完成。
- 「难度」是常见考察级别，不代表题目实际难度；同一模板在不同题里可能跨越两档。
- 「难度」是常见考察级别，不代表题目实际难度；同一模板在不同题里可能跨越两档。

## 与其他文件的关系

- 知识点体系见 `core/knowledge/L0` ~ `L6`。
- 高频错误排查见 `core/mistakes/`。
