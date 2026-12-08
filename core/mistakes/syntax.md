---
module: core/mistakes/syntax
version: 2.4.8
last_updated: 2026-12-08
topics: ["数据类型溢出", "数组越界", "初始化遗漏", "输入输出混用"]
---

# OI 常见错误与易错点汇总

> 本文档整理信息学竞赛中高频出现的代码错误和思维误区，按类别分类，方便快速查阅。

---

## 一、数据类型与溢出

### 1.1 int 溢出（最高频错误）

**典型场景**：

| 场景 | 错误写法 | 正确写法 |
|------|---------|---------|
| 两个 int 相乘 | `int ans = a * b;` | `ll ans = (ll)a * b;` |
| 前缀和 | `int s = s[i-1] + a[i];` | `ll s = s[i-1] + a[i];` |
| 组合数 | `int c = fac[n] / fac[k];` | `ll c = fac[n] * inv(fac[k]) % MOD;` |
| 面积/距离 | `int area = w * h;` | `ll area = (ll)w * h;` |
| 区间数量 | `int cnt = (r-l+1) * (r-l+2) / 2;` | `ll cnt = (ll)(r-l+1) * (r-l+2) / 2;` |

**判断规则**：只要涉及乘法、连续加法（如前缀和）、方案数、面积、距离，优先用 `long long`。

### 1.2 long long 格式化错误

```cpp
ll x = 1e18;
printf("%d\n", x);   // 错！输出截断或乱码
printf("%lld\n", x); // 正确
cout << x << endl;    // 正确
```

### 1.3 负数取模

```cpp
int x = -7 % 3;  // C++ 中结果为 -1，不是 2
// 正确的取模：
int mod = ((x % m) + m) % m;
```

### 1.4 0 的负数次幂

```cpp
int base = 0;
ll ans = qpow(base, -1, MOD);  // 0 没有逆元！
```

---

---

## 二、数组与下标

### 2.1 下标从 0 还是从 1

这是最常见的新手错误。**必须统一**：

```cpp
// 从 1 开始（推荐 OI 使用）
int a[N];
rep(i, 1, n) cin >> a[i];

// 从 0 开始
int a[N];
rep(i, 0, n-1) cin >> a[i];
```

**常见出错场景**：
- 树状数组：`update(i, val)` 中 `i` 从 1 开始，传了 0 会死循环
- 线段树：`query(1, 1, n, l, r)` 下标必须和 build 一致
- 前缀和：`s[i] = s[i-1] + a[i]`，从 1 开始时 `s[0] = 0`

### 2.2 数组越界

```cpp
int a[N];  // N = 100010
// 错误：a[n] 可能越界（当下标从 0 开始且 n == N 时）
for (int i = 0; i <= n; i++) a[i]++;  // 当 n == N 时越界

// 安全做法：数组开大一点
int a[N + 5];
```

### 2.3 多维数组大小

```cpp
int a[1000][1000];  // 约 4MB，通常没问题
int a[10000][10000]; // 约 400MB，直接 MLE！
// 10000 * 10000 * 4 bytes = 400,000,000 bytes ≈ 381 MB
```

**经验**：1MB ≈ 250,000 个 int，或 125,000 个 long long。

---

---

## 三、初始化问题

### 3.1 多组数据未清空

```cpp
int T; cin >> T;
while (T--) {
    // 忘记清空！上一组数据残留
    // 必须清空：数组、vector、队列、栈、标记数组、答案变量
    memset(vis, 0, sizeof(vis));
    memset(head, 0, sizeof(head));
    cnt = 0; ans = 0;
    while (!q.empty()) q.pop();
}
```

### 3.2 全局变量 vs 局部变量

```cpp
int a[N];  // 全局数组，自动初始化为 0

int main() {
    int b[N];  // 局部数组，值随机！必须手动初始化
    memset(b, 0, sizeof(b));
}
```

### 3.3 结构体初始化

```cpp
struct Node { int val, lazy; } tree[N*4];
// 全局自动初始化为 0，局部不会
// 局部使用时：
Node tree[N*4] = {};  // 全部初始化为 0
```

---

---

## 四、输入输出问题

### 4.1 cin 混用 scanf

```cpp
int n; scanf("%d", &n);
string s; cin >> s;  // 可能出问题！
// 解决：统一用一种，或加 ios::sync_with_stdio(false)
```

### 4.2 文件读写

```cpp
// 比赛中必须写，本地测试时注释掉
freopen("problem.in", "r", stdin);
freopen("problem.out", "w", stdout);

// 常见错误：文件名拼错、忘记注释导致本地测试读不到输入
```

### 4.3 输出格式

```cpp
// 多余空格
for (int i = 1; i <= n; i++) printf("%d ", a[i]);  // 末尾多了空格
// 正确：
for (int i = 1; i <= n; i++) printf("%d%c", a[i], " \n"[i==n]);

// 换行问题
printf("%d\n", ans);  // 每组答案后要换行
```

### 4.4 long long 读入

```cpp
ll x;
scanf("%d", &x);   // 错！应该用 %lld
scanf("%lld", &x);  // 正确
cin >> x;           // 正确
```

---

---

## 五、逻辑错误

### 5.1 off-by-one（差一错误）

```cpp
// 区间 [l, r] 的长度
int len = r - l;      // 错！
int len = r - l + 1;  // 正确

// 二分边界
int lo = 1, hi = n;
while (lo < hi) { ... }   // 可能漏掉 lo == hi 的情况
while (lo <= hi) { ... }  // 闭区间二分
```

### 5.2 排序比较函数

```cpp
// 错误：比较函数必须返回严格小于，不能返回 <=
sort(a, a+n, [](int x, int y) { return x <= y; });  // 可能死循环或运行时错误

// 正确：
sort(a, a+n, [](int x, int y) { return x < y; });
```

### 5.3 DFS 回溯遗漏

```cpp
void dfs(int step) {
    for (int i = 0; i < n; i++) {
        if (!vis[i]) {
            vis[i] = true;
            dfs(step + 1);
            vis[i] = false;  // 忘记取消标记！
        }
    }
}
```

### 5.4 贪心未证明正确性

```cpp
// 错误示范：直接按结束时间排序选区间
// 反例：[1,5], [2,3], [4,6] — 按结束时间排序选 [2,3] 和 [4,6]，但 [1,5] 和 [4,6] 不重叠
// 必须证明贪心策略的正确性
```

---

---

## 八、CCF 教材补充易错点

### 8.1 浮点数比较误差

**典型场景**：

| 场景 | 错误写法 | 正确写法 |
|------|---------|---------|
| 浮点数相等比较 | `if (a == b)` | 转为乘法：`if (a * c == b * c)` 或用 eps |
| 整数除法精度丢失 | `int ans = a / b;`（当需要精确值时） | `double ans = (double)a / b;` |
| 实数二分死循环 | `while (lo < hi)` | 限定次数：`for (int i = 0; i < 60; i++)` |

**说明**：实数运算存在误差，直接用 `==` 比较可能出错。CCF 入门篇例 3.3.7 中，`dis/3` 和 `dis/1.2` 因除不尽产生误差，应转换为乘法运算。

### 8.2 scanf/printf 特有错误

```cpp
// scanf 没有精度控制
scanf("%5.2f", &a);   // 错！非法格式
scanf("%f", &a);       // 正确

// scanf 必须用取地址符
scanf("%d", a);        // 错！缺少 &
scanf("%d", &a);       // 正确

// printf 格式符与变量类型不匹配
printf("%d\n", x);     // 当 x 是 long long 时输出截断
printf("%lld\n", x);   // 正确

// scanf 格式串中的非格式字符
scanf("%d:%d", &h, &m); // 输入时也要输入冒号
```

### 8.3 指针相关错误

```cpp
// 野指针：使用未初始化的指针
int *p; *p = 5;  // 错！p 未初始化，指向未知地址

// 内存泄漏：new 和 delete 不配对
int *p = new int[100];
// ... 使用后忘记 delete[]
delete[] p;  // 必须配对

// 数组名不可赋值
int a[10];
a++;  // 错！数组名是常量指针
```

### 8.4 循环队列判空判满

```cpp
// front == rear 既可能是空也可能是满
// 解决方案：
// 方案1：额外维护 size 变量
// 方案2：数组开大一个位置，牺牲一个空间
// 方案3：使用标记变量
```

### 8.5 快速排序最坏情况

```cpp
// 已排序数组选第一个元素作基准 → O(n ^ 2)
// 解决方案：
// 1. 随机选择基准
// 2. 三数取中法
// 3. 直接使用 STL sort()（内部已优化）
```

### 8.6 BST 退化

```cpp
// 有序输入时 BST 退化为链，查找 O(n)
// 解决方案：
// 1. 随机打乱输入
// 2. 使用平衡树（Treap、Splay）
// 3. 直接使用 set/map（基于红黑树）
```

### 8.7 Floyd 枚举顺序

```cpp
// Floyd 枚举中间点 k 必须在最外层
for (int k = 1; k <= n; k++)           // k 必须在最外层
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j]);

// 错误写法（i 在最外层）：
for (int i = 1; i <= n; i++)           // 错！
    for (int k = 1; k <= n; k++)
        for (int j = 1; j <= n; j++)
            ...
```

### 8.8 无根树邻接表空间

```cpp
// 无根树的边数为 2(n-1)，邻接表数组需开两倍空间
int head[N], to[M], nxt[M];
// M 至少为 2 * (N - 1)，通常开 2*N 或 4*N
```

### 8.9 递归效率问题

```cpp
// Fibonacci 朴素递归复杂度 O(2^n)，大量重复计算
int fib(int n) {
    if (n <= 1) return n;
    return fib(n-1) + fib(n-2);  // 大量重复计算
}

// 解决方案：记忆化递归
int memo[N];
int fib(int n) {
    if (n <= 1) return n;
    if (memo[n]) return memo[n];
    return memo[n] = fib(n-1) + fib(n-2);
}
```

### 8.10 竞赛环境相关

```cpp
// 修改程序后必须重新编译，否则运行的仍是旧版本
// 每个程序只能有一个 main 函数
// using namespace std; 不能遗漏
// 竞赛中文件名通常不含路径
// Linux 与 Windows 换行符不同（\n vs \r\n）
// code::Blocks 是 NOI Linux 2.0 标准环境下的 IDE
```
