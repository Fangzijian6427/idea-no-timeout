---
module: core/mistakes/algorithm
version: 2.4.8
last_updated: 2026-12-08
topics: ["Dijkstra", "并查集", "线段树", "哈希"]
---

# OI 常见错误与易错点汇总

> 本文档整理信息学竞赛中高频出现的代码错误和思维误区，按类别分类，方便快速查阅。

---

## 六、算法特有错误

### 6.1 最短路

```cpp
// Dijkstra 不能处理负权边！
// 有负权边时用 SPFA 或 Bellman-Ford

// SPFA 必须检测负环
if (cnt[v] > n) { /* 存在负环 */ }
```

### 6.2 并查集

```cpp
// 路径压缩和按秩合并不能同时用于可撤销并查集
// 可撤销并查集只能用按秩合并，不能用路径压缩
```

### 6.3 线段树

```cpp
// pushdown 忘记调用
void update(int p, int l, int r, int ql, int qr, int val) {
    if (ql <= l && r <= qr) { tree[p] += val * (r-l+1); lazy[p] += val; return; }
    pushdown(p, r-l+1);  // 忘记这行！
    // ...
}

// 乘法标记和加法标记的顺序（线段树2）
// 先乘后加：new_val = old_val * mul + add
// pushdown 时先下传乘法标记，再下传加法标记
```

### 6.4 哈希冲突

```cpp
// 单哈希可能被卡
// 重要题目用双哈希或自然溢出 ull
typedef unsigned long long ull;
const ull BASE = 131;
// 不取模，利用 ull 自然溢出
```

### 6.5 树上问题

```cpp
// LCA 查询前必须先 bfs 预处理
// 树链剖分中，重链跳转时注意深度判断
// 点分治中，calc 函数统计时必须减去同一子树内的贡献（容斥）
```

---
