---
module: core/templates/geometry
version: 2.4.8
last_updated: 2026-12-08
topics: ["计算几何", "扫描线", "CDQ分治", "整体二分", "莫队"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 23. 莫队算法

```cpp
// 时间复杂度：O(N sqrt(N))
// 空间复杂度：O(N)
// 测试1: 区间众数查询
// 测试2: 区间不同数统计
int block;
struct Query { int l, r, id; } q[N];
int ans[N], cnt[M], cur;

bool cmp(Query a, Query b) {
    return (a.l/block != b.l/block) ? a.l/block < b.l/block : a.r < b.r;
}
void add(int pos) { /* 添加位置 pos 的贡献 */ }
void del(int pos) { /* 删除位置 pos 的贡献 */ }

void mo(int n, int m) {
    block = sqrt(n);
    sort(q+1, q+m+1, cmp);
    int L = 1, R = 0;
    rep(i, 1, m) {
        while(L > q[i].l) add(--L);
        while(R < q[i].r) add(++R);
        while(L < q[i].l) del(L++);
        while(R > q[i].r) del(R--);
        ans[q[i].id] = cur;
    }
}
```

---

## 29. 计算几何基础

```cpp
// 时间复杂度：O(1) 基本运算
// 空间复杂度：O(1)
// 测试1: cross((0,0)-(1,0)-(0,1)) > 0
// 测试2: dist((0,0)-(3,4)) = 5.0
struct Point {
    ll x, y;
    Point(ll x=0, ll y=0) : x(x), y(y) {}
    Point operator-(const Point& b) const { return Point(x-b.x, y-b.y); }
    ll operator^(const Point& b) const { return x*b.y - y*b.x; }  // 叉积
    ll operator*(const Point& b) const { return x*b.x + y*b.y; }  // 点积
    bool operator<(const Point& b) const { return x < b.x || (x == b.x && y < b.y); }
};

// 凸包（Andrew 算法）
vector<Point> convexHull(vector<Point> p) {
    int n = p.size(), m = 0;
    sort(p.begin(), p.end());
    vector<Point> q(n*2);
    for(int i = 0; i < n; q[m++] = p[i++])
        while(m > 1 && ((q[m-1]-q[m-2])^(p[i]-q[m-2])) <= 0) m--;
    for(int i = n-2, t = m; i >= 0; q[m++] = p[i--])
        while(m > t && ((q[m-1]-q[m-2])^(p[i]-q[m-2])) <= 0) m--;
    q.resize(m-1);
    return q;
}

// 两点距离的平方
ll dist2(Point a, Point b) { return (a.x-b.x)*(a.x-b.x) + (a.y-b.y)*(a.y-b.y); }
```

---

---

## 35. CDQ 分治（三维偏序）

```cpp
// 时间复杂度：O(N log^2 N)
// 空间复杂度：O(N)
struct Node { int x, y, z, id, ans; } a[N], tmp[N];
int c[N], n, k;

void add(int i, int val) { for (; i <= k; i += i&(-i)) c[i] += val; }
int query(int i) { int s = 0; for (; i > 0; i -= i&(-i)) s += c[i]; return s; }

void cdq(int l, int r) {
    if (l == r) return;
    int mid = (l + r) / 2;
    cdq(l, mid); cdq(mid + 1, r);
    sort(a+l, a+mid+1, [](Node &a, Node &b) { return a.y < b.y; });
    sort(a+mid+1, a+r+1, [](Node &a, Node &b) { return a.y < b.y; });
    int j = l;
    for (int i = mid+1; i <= r; i++) {
        while (j <= mid && a[j].y <= a[i].y) { add(a[j].z, 1); j++; }
        a[i].ans += query(a[i].z);
    }
    rep(i, l, j-1) add(a[i].z, -1);
}
```

---

---

## 36. 整体二分（静态区间第 k 小）

```cpp
// 时间复杂度：O((N+Q) log V)
// 空间复杂度：O(N+Q)
// 测试1: 静态区间第k小
// 测试2: 动态区间第k小
struct Query { int l, r, k, id; } q[N], qL[N], qR[N];
int ans[N];

void solve(int ql, int qr, int valL, int valR) {
    if (ql > qr) return;
    if (valL == valR) {
        rep(i, ql, qr) ans[q[i].id] = valL;
        return;
    }
    int mid = (valL + valR) / 2;
    int cntL = 0, cntR = 0;
    // 用树状数组统计 <= mid 的元素个数
    rep(i, ql, qr) {
        int cnt = query(q[i].r) - query(q[i].l - 1);
        if (q[i].k <= cnt) qL[++cntL] = q[i];
        else { q[i].k -= cnt; qR[++cntR] = q[i]; }
    }
    // 将 <= mid 的数加入树状数组（此处省略具体实现）
    memcpy(q + ql, qL + 1, sizeof(Query) * cntL);
    memcpy(q + ql + cntL, qR + 1, sizeof(Query) * cntR);
    solve(ql, ql + cntL - 1, valL, mid);
    solve(ql + cntL, qr, mid + 1, valR);
}
```

---

---

## 43. 扫描线（矩形面积并）

```cpp
// 时间复杂度：O(N log N)
// 空间复杂度：O(N)
// 测试1: 两个重叠矩形 -> 总面积=正确值
// 测试2: 不重叠矩形 -> 总面积=各自面积之和
// 离散化 + 线段树维护区间覆盖长度
struct Event { ll x, y1, y2, val; };  // val: +1 入边, -1 出边
int ys[N*2], ycnt;
ll tree[N*8], cnt[N*8];

void pushup(int p, int l, int r) {
    if (cnt[p]) tree[p] = ys[r+1] - ys[l];
    else if (l == r) tree[p] = 0;
    else tree[p] = tree[p*2] + tree[p*2+1];
}

void update(int p, int l, int r, int ql, int qr, int val) {
    if (ql <= l && r <= qr) { cnt[p] += val; pushup(p, l, r); return; }
    int mid = (l + r) / 2;
    if (ql <= mid) update(p*2, l, mid, ql, qr, val);
    if (qr > mid) update(p*2+1, mid+1, r, ql, qr, val);
    pushup(p, l, r);
}

ll scanLine(vector<Event>& ev, int n) {
    sort(all(ev), [](Event& a, Event& b) { return a.x < b.x; });
    sort(ys+1, ys+1+ycnt);
    ycnt = unique(ys+1, ys+1+ycnt) - ys - 1;
    ll ans = 0;
    rep(i, 0, (int)ev.size()-2) {
        int y1 = lower_bound(ys+1, ys+1+ycnt, ev[i].y1) - ys;
        int y2 = lower_bound(ys+1, ys+1+ycnt, ev[i].y2) - ys - 1;
        update(1, 1, ycnt, y1, y2, ev[i].val);
        ans += tree[1] * (ev[i+1].x - ev[i].x);
    }
    return ans;
}
```

---
