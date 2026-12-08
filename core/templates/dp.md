---
module: core/templates/dp
version: 2.4.8
last_updated: 2026-12-08
topics: ["悬线法", "背包", "区间DP", "树形DP", "状压DP", "数位DP"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 33. 悬线法（最大全 1 子矩阵）

```cpp
// 时间复杂度：O(NM)
// 空间复杂度：O(NM)
int n, m;
char grid[N][N];
int up[N][N], L[N][N], R[N][N];

int maximalRectangle() {
    int ans = 0;
    rep(i, 1, n) {
        rep(j, 1, m) {
            if (grid[i][j] == '1') {
                up[i][j] = up[i-1][j] + 1;
                L[i][j] = L[i][j-1] + 1;
            } else { up[i][j] = 0; L[i][j] = 0; }
        }
        per(j, m, 1) {
            if (grid[i][j] == '1') R[i][j] = R[i][j+1] + 1;
            else R[i][j] = 0;
        }
        rep(j, 1, m) {
            if (grid[i][j] == '1' && i > 1 && grid[i-1][j] == '1') {
                L[i][j] = min(L[i][j], L[i-1][j]);
                R[i][j] = min(R[i][j], R[i-1][j]);
            }
            ans = max(ans, up[i][j] * (L[i][j] + R[i][j] - 1));
        }
    }
    return ans;
}
```

---

## 53. 背包问题（0-1 / 完全 / 多重）

```cpp
// 时间复杂度：O(NV)  空间复杂度：O(V)
// 测试1: 物品 (w,v)=(1,1),(3,4),(4,5), V=6 -> 0-1 背包答案 6（选第 1、3 件）
// 测试2: 同上完全背包 -> 答案 8（拿两件重量 3、价值 4 的物品）
int n, V;
int w[N], v[N], c[N];   // 重量、价值、件数（多重背包用）
ll f[N];                // f[j] = 容量 j 下的最优价值

void zeroOne() {
    fill(f, f + V + 1, 0);
    rep(i, 1, n)
        per(j, V, w[i]) f[j] = max(f[j], f[j - w[i]] + v[i]);
}

void complete() {
    fill(f, f + V + 1, 0);
    rep(i, 1, n)
        rep(j, w[i], V) f[j] = max(f[j], f[j - w[i]] + v[i]);
}

void multiple() {                      // 二进制拆分，O(V * Σlog c_i)
    fill(f, f + V + 1, 0);
    rep(i, 1, n) {
        int left = c[i];
        for (int k = 1; k <= left; k <<= 1) {
            left -= k;
            per(j, V, k * w[i])
                f[j] = max(f[j], f[j - k * w[i]] + (ll)k * v[i]);
        }
        if (left) per(j, V, left * w[i])
            f[j] = max(f[j], f[j - left * w[i]] + (ll)left * v[i]);
    }
}
```

要点：
- 0-1 背包倒序枚举容量，完全背包正序，顺序写反是最常见的错。
- 多重背包二进制拆分后按 0-1 背包做，不要拆成 c 件逐件枚举。
- 求方案数时把 `max` 换成加法并取模，且 0-1 背包仍要倒序。

---

## 54. 区间 DP（石子合并）

```cpp
// 时间复杂度：O(N^3)  空间复杂度：O(N^2)
// 测试: a = {4,5,9} -> 最小合并代价 27（先 4+5=9，再 9+9=18）
int a[N];
ll s[N];        // 前缀和
ll f[N][N];     // f[l][r] = 把 [l, r] 合并成一堆的最小代价

ll intervalDP(int n) {
    rep(i, 1, n) s[i] = s[i-1] + a[i];
    rep(i, 1, n) f[i][i] = 0;
    rep(len, 2, n)                                  // 区间长度从小到大
        for (int l = 1, r = len; r <= n; l++, r++) {
            f[l][r] = LINF;
            rep(k, l, r - 1)                        // 枚举最后一次合并的分割点
                f[l][r] = min(f[l][r],
                              f[l][k] + f[k+1][r] + s[r] - s[l-1]);
        }
    return f[1][n];
}
```

要点：
- 必须先枚举长度、再枚举起点，保证子区间先算完。
- 环形问题把数组复制一倍接在后面。
- 合并代价是「两段之和」，用前缀和 O(1) 取。

---

## 55. 树形 DP（最大权独立集 + 换根）

```cpp
// 时间复杂度：O(N)  空间复杂度：O(N)
// 测试1: 1-2, 1-3，权值 {1,2,3} -> 独立集最大 5（选 2、3）
// 测试2: 三点链 1-2-3 -> 所有点到其他点距离和最小为 2（取 2 号点）
vector<int> adj[N];
ll val[N];
ll f[N][2];            // f[u][0/1] = u 不选/选 时子树内的最大权和

void dfsTree(int u, int fa) {
    f[u][0] = 0;
    f[u][1] = val[u];
    for (int v : adj[u]) {
        if (v == fa) continue;
        dfsTree(v, u);
        f[u][0] += max(f[v][0], f[v][1]);
        f[u][1] += f[v][0];
    }
}

// 换根 DP：求 Σdist(u, v) 最小的结点（边权为 1）
ll down[N];      // down[u] = 子树内所有点到 u 的距离和
int sz[N];
void dfsDown(int u, int fa) {
    sz[u] = 1; down[u] = 0;
    for (int v : adj[u]) {
        if (v == fa) continue;
        dfsDown(v, u);
        sz[u] += sz[v];
        down[u] += down[v] + sz[v];
    }
}
void dfsUp(int u, int fa, int n) {
    for (int v : adj[u]) {
        if (v == fa) continue;
        down[v] = down[u] + (n - 2 * sz[v]);         // 换根公式
        dfsUp(v, u, n);
    }
}
```

要点：
- 第一遍自底向上求子树信息，第二遍自顶向下把父节点贡献推给子节点。
- 换根公式按「跨边移动会改变多少点的距离」推，边权不为 1 时乘以边权。

---

## 56. 状压 DP（TSP）

```cpp
// 时间复杂度：O(2^N * N^2)  空间复杂度：O(2^N * N)
// 测试: 三点等边权 1 的完全图 -> 最短回路 3
const int MAXN = 17;       // 2^17 * 17 * 8B ≈ 17MB，n 再大要换做法
int n;
ll d[MAXN][MAXN];          // 点对距离
ll f[1 << MAXN][MAXN];     // f[S][i] = 已访问集合 S、当前在 i 的最小代价

ll tsp() {
    memset(f, 0x3f, sizeof(f));     // 0x3f3f... 即 LINF
    f[1][0] = 0;                    // 从 0 号点出发
    for (int S = 1; S < (1 << n); S++)
        for (int i = 0; i < n; i++) {
            if (!((S >> i) & 1) || f[S][i] == LINF) continue;
            for (int j = 0; j < n; j++) {
                if ((S >> j) & 1) continue;
                int T = S | (1 << j);
                f[T][j] = min(f[T][j], f[S][i] + d[i][j]);
            }
        }
    ll ans = LINF;
    for (int i = 0; i < n; i++)
        ans = min(ans, f[(1 << n) - 1][i] + d[i][0]);
    return ans;
}

// 枚举 S 的全部非空子集（子集 DP 常用）
void enumSubset(int S) {
    for (int T = S; T; T = (T - 1) & S) {
        // 处理子集 T
    }
}
```

要点：
- 状态数按 2 ^ n 估算；n 超过 `MAXN` 时要先扩数组并核对内存（2 ^ n * n * 8B），n 到 20 以上通常要换做法。
- `f` 是二维大数组，放全局；多组数据要按需清空涉及的状态而不是整个 memset。

---

## 57. 数位 DP

```cpp
// 时间复杂度：O(位数 * 状态数 * 10)  空间复杂度：O(位数 * 状态数)
// 测试: countUpTo(100) = 81（0..100 中不含 4、且不含连续 62 的数共 81 个）
// 求 [0, x] 中「不含数字 4、不含连续 62」的数的个数
int dig[20];
ll memo[20][2];
bool vis[20][2];

ll dfs(int pos, int six, bool limit) {
    if (pos < 0) return 1;
    if (!limit && vis[pos][six]) return memo[pos][six];
    ll res = 0;
    int up = limit ? dig[pos] : 9;
    for (int d = 0; d <= up; d++) {
        if (d == 4) continue;
        if (six && d == 2) continue;
        res += dfs(pos - 1, d == 6, limit && d == up);
    }
    if (!limit) { vis[pos][six] = true; memo[pos][six] = res; }
    return res;
}

ll countUpTo(ll x) {
    if (x < 0) return 0;
    int len = 0;
    while (x) { dig[len++] = int(x % 10); x /= 10; }
    memset(vis, 0, sizeof(vis));
    return dfs(len - 1, 0, true);
}

ll rangeCount(ll L, ll R) { return countUpTo(R) - countUpTo(L - 1); }
```

要点：
- 记忆化只在 `limit == false` 时生效，贴着上界的分支不能复用。
- 前导零是否合法要单独用 `lead` 标记，本题前导零不影响判定，所以省略。
- 答案超过 int，统一用 `ll`；`countUpTo(0)` 会返回 1（数字 0 本身），需要排除时单独处理。

---

## 与其他文件的关系

- 背包、递推等概念见 [L2 2.6 简单动态规划](../knowledge/L2-popularization.md#26-简单动态规划)，进阶模型见 [L4 4.4 DP 进阶](../knowledge/L4-provincial.md#44-dp-进阶)。
- 完整模板索引见 [README.md](README.md)。
