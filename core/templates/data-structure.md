---
module: core/templates/data-structure
version: 2.4.8
last_updated: 2026-12-08
topics: ["并查集", "线段树", "树状数组", "单调栈", "单调队列", "ST表", "Treap", "主席树", "分块", "链表", "堆", "哈希表"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 1. 并查集

```cpp
// 时间复杂度：O(α(N)) 近似常数
// 空间复杂度：O(N)
// 测试1: union(1,2),union(2,3) -> find(1)==find(3)=true
// 测试2: union(4,5) -> find(1)==find(4)=false
struct DSU {
    int fa[N], sz[N];
    void init(int n) { rep(i,1,n) fa[i]=i, sz[i]=1; }
    int find(int x) { return fa[x]==x ? x : fa[x]=find(fa[x]); }
    bool merge(int x, int y) {
        x=find(x); y=find(y);
        if(x==y) return false;
        if(sz[x]<sz[y]) swap(x,y);
        fa[y]=x; sz[x]+=sz[y];
        return true;
    }
    int size(int x) { return sz[find(x)]; }
};
```

---

## 2. 线段树（区间加，区间求和）

```cpp
// 时间复杂度：O(log N) 单点/区间操作
// 空间复杂度：O(4N)
// 测试1: build [1,2,3,4,5] -> query(1,3) = 6
// 测试2: update(2,10) -> query(1,3) = 14
// 测试3: query_range(0,4) = 24
struct SegTree {
    ll tree[N*4], lazy[N*4];
    void pushdown(int p, int len) {
        if(lazy[p]) {
            tree[p*2] += lazy[p]*(len-len/2);
            tree[p*2+1] += lazy[p]*(len/2);
            lazy[p*2] += lazy[p];
            lazy[p*2+1] += lazy[p];
            lazy[p] = 0;
        }
    }
    void update(int p,int l,int r,int ql,int qr,ll val) {
        if(ql<=l && r<=qr) { tree[p]+=val*(r-l+1); lazy[p]+=val; return; }
        pushdown(p,r-l+1);
        int mid=(l+r)/2;
        if(ql<=mid) update(p*2,l,mid,ql,qr,val);
        if(qr>mid) update(p*2+1,mid+1,r,ql,qr,val);
        tree[p]=tree[p*2]+tree[p*2+1];
    }
    ll query(int p,int l,int r,int ql,int qr) {
        if(ql<=l && r<=qr) return tree[p];
        pushdown(p,r-l+1);
        int mid=(l+r)/2; ll res=0;
        if(ql<=mid) res+=query(p*2,l,mid,ql,qr);
        if(qr>mid) res+=query(p*2+1,mid+1,r,ql,qr);
        return res;
    }
};
```

---

## 3. 树状数组

```cpp
// 时间复杂度：O(log N) 单点/区间操作
// 空间复杂度：O(N)
// 测试1: add(1,1),add(2,2) -> query(2)=3
// 测试2: range_sum(0,2) -> 可自行验证
struct BIT {
    int n;
    ll tree[N];
    void init(int n_) { n = n_; fill(tree, tree + n + 1, 0); }
    void update(int i, ll val) { for(;i<=n;i+=i&(-i)) tree[i]+=val; }
    ll query(int i) { ll s=0; for(;i>0;i-=i&(-i)) s+=tree[i]; return s; }
    ll rangeQuery(int l,int r) { return query(r)-query(l-1); }
};
```

---

## 4. 单调栈

```cpp
// 时间复杂度：O(N)
// 空间复杂度：O(N)
// 测试1: [2,1,5,6,2,3] -> 下一个更小元素
// 测试2: [1,2,3,4,5] -> 单调递增场景
// 求每个元素左边第一个比它小的元素
int stk[N], top = 0;
int L[N]; // L[i] = 左边第一个比 a[i] 小的下标
rep(i, 1, n) {
    while(top && a[stk[top]] >= a[i]) top--;
    L[i] = stk[top] ? stk[top] : 0;
    stk[++top] = i;
}
```

---

## 5. 单调队列（滑动窗口最值）

```cpp
// 时间复杂度：O(N) 每元素至多入队、出队一次
// 空间复杂度：O(N)
// 滑动窗口最小值
int q[N], head = 1, tail = 0;
rep(i, 1, n) {
    while(head <= tail && q[head] < i-k+1) head++;
    while(head <= tail && a[q[tail]] >= a[i]) tail--;
    q[++tail] = i;
    if(i >= k) printf("%d ", a[q[head]]);
}
```

---

## 6. ST 表（O(1) 区间最值）

```cpp
// 时间复杂度：O(N log N) 预处理，O(1) 查询
// 空间复杂度：O(N)
int st[N][20], Log[N];
void init() {
    Log[1] = 0;
    rep(i, 2, n) Log[i] = Log[i/2] + 1;
    rep(i, 1, n) st[i][0] = a[i];
    rep(j, 1, 19) rep(i, 1, n-(1<<j)+1)
        st[i][j] = max(st[i][j-1], st[i+(1<<(j-1))][j-1]);
}
int query(int l, int r) {
    int k = Log[r-l+1];
    return max(st[l][k], st[r-(1<<k)+1][k]);
}
```

---

## 22. Treap（平衡树）

```cpp
// 时间复杂度：O(log N) 期望
// 空间复杂度：O(N)
// 测试1: 插入/删除/查找测试
// 测试2: 求第k大元素
mt19937 rng(42);
struct Treap {
    int ls, rs, val, pri, sz;
} tr[N];
int tot, root;

int newNode(int val) {
    tr[++tot] = {0, 0, val, (int)rng(), 1};
    return tot;
}
void pushup(int p) { tr[p].sz = tr[tr[p].ls].sz + tr[tr[p].rs].sz + 1; }
void split(int p, int val, int &x, int &y) {
    if(!p) { x=y=0; return; }
    if(tr[p].val <= val) { x=p; split(tr[p].rs, val, tr[p].rs, y); }
    else { y=p; split(tr[p].ls, val, x, tr[p].ls); }
    pushup(p);
}
int merge(int x, int y) {
    if(!x||!y) return x|y;
    if(tr[x].pri > tr[y].pri) { tr[x].rs=merge(tr[x].rs, y); pushup(x); return x; }
    else { tr[y].ls=merge(x, tr[y].ls); pushup(y); return y; }
}
void insert(int val) {
    int x, y;
    split(root, val, x, y);
    root = merge(merge(x, newNode(val)), y);
}
int kth(int p, int k) {
    while(true) {
        if(k <= tr[tr[p].ls].sz) p = tr[p].ls;
        else if(k == tr[tr[p].ls].sz+1) return p;
        else { k -= tr[tr[p].ls].sz+1; p = tr[p].rs; }
    }
}
```

---

## 27. 可持久化线段树（主席树）

```cpp
// 时间复杂度：O(log N) 单点/区间操作
// 空间复杂度：O(4N)
// 测试1: 序列 [3,1,2,5,4]，query(root[0], root[5], 1, 5, 1) = 1（全局最小值）
// 测试2: 同序列第 2 小 query(root[0], root[5], 1, 5, 2) = 2
// 测试3: 区间 [2,5] 第 2 小 query(root[1], root[5], 1, 5, 2) = 2（区间值 [1,2,5,4]）
struct Node { int ls, rs, cnt; } tr[N * 40];
int tot, root[N];

int build(int l, int r) {
    int p = ++tot;
    if(l == r) return p;
    int mid = (l + r) / 2;
    tr[p].ls = build(l, mid);
    tr[p].rs = build(mid+1, r);
    return p;
}

int update(int pre, int l, int r, int pos) {
    int p = ++tot; tr[p] = tr[pre];
    tr[p].cnt++;
    if(l == r) return p;
    int mid = (l + r) / 2;
    if(pos <= mid) tr[p].ls = update(tr[pre].ls, l, mid, pos);
    else tr[p].rs = update(tr[pre].rs, mid+1, r, pos);
    return p;
}

int query(int pre, int now, int l, int r, int k) {
    if(l == r) return l;
    int mid = (l + r) / 2;
    int cnt = tr[tr[now].ls].cnt - tr[tr[pre].ls].cnt;
    if(k <= cnt) return query(tr[pre].ls, tr[now].ls, l, mid, k);
    else return query(tr[pre].rs, tr[now].rs, mid+1, r, k-cnt);
}
```

---

---

## 32. 分块

```cpp
// 时间复杂度：O(sqrt(N)) 每次操作
// 空间复杂度：O(N)
// 测试1: 区间加/区间求和
// 测试2: 区间小于k的元素个数
int n, block, cnt;
int a[N], bl[N], L[N], R[N];
ll add_tag[N], sum[N];

void build() {
    block = sqrt(n);
    cnt = n / block + (n % block != 0);
    rep(i, 1, cnt) { L[i] = (i-1)*block+1; R[i] = min(i*block, n); }
    rep(i, 1, n) { bl[i] = (i-1)/block+1; sum[bl[i]] += a[i]; }
}

void update(int l, int r, int val) {
    if (bl[l] == bl[r]) {
        rep(i, l, r) a[i] += val, sum[bl[i]] += val;
        return;
    }
    rep(i, l, R[bl[l]]) a[i] += val, sum[bl[i]] += val;
    rep(i, bl[l]+1, bl[r]-1) add_tag[i] += val, sum[i] += val*(R[i]-L[i]+1);
    rep(i, L[bl[r]], r) a[i] += val, sum[bl[i]] += val;
}

ll query(int l, int r) {
    ll res = 0;
    if (bl[l] == bl[r]) { rep(i, l, r) res += a[i]; return res; }
    rep(i, l, R[bl[l]]) res += a[i];
    rep(i, bl[l]+1, bl[r]-1) res += sum[i];
    rep(i, L[bl[r]], r) res += a[i];
    return res;
}
```

---

---

## 45. 链表（数组模拟单链表）

```cpp
// 时间复杂度：O(1) 插入/删除，O(N) 遍历
// 空间复杂度：O(N)
// 数组模拟单链表（邻接表）
int head[N], to[M], nxt[M], cnt;
void init() { memset(head, -1, sizeof(head)); cnt = 0; }
void insert(int u, int v) {
    to[cnt] = v; nxt[cnt] = head[u]; head[u] = cnt++;
}
// 遍历 u 的所有邻接节点
for (int i = head[u]; ~i; i = nxt[i]) {
    int v = to[i]; // 处理 v
}
```

---

## 46. 双向链表（数组模拟）

```cpp
// 时间复杂度：O(1) 插入/删除
// 空间复杂度：O(N)
int l[N], r[N], e[N], idx;
void init() { r[0] = 1; l[1] = 0; idx = 2; }
// 在节点 k 右边插入 x
void insert(int k, int x) {
    e[idx] = x; l[idx] = k; r[idx] = r[k];
    l[r[k]] = idx; r[k] = idx++;
}
// 删除节点 k
void remove(int k) { l[r[k]] = l[k]; r[l[k]] = r[k]; }
```

---

## 47. 循环队列（数组模拟）

```cpp
// 时间复杂度：O(1) 入队/出队
// 空间复杂度：O(N)
int q[N], head, tail;
void init() { head = tail = 0; }
void push(int x) { q[tail++] = x; if (tail == N) tail = 0; }
int pop() { int x = q[head++]; if (head == N) head = 0; return x; }
bool empty() { return head == tail; }
int front() { return q[head]; }
```

---

## 48. 手写堆（小根堆）

```cpp
// 时间复杂度：O(log N) 插入/删除
// 空间复杂度：O(N)
// 测试1: [3,1,4,1,5] -> 最小堆顶=1
// 测试2: 堆排序输出升序序列
int heap[N], sz;
void push(int x) {
    heap[++sz] = x;
    for (int i = sz; i > 1 && heap[i] < heap[i/2]; i /= 2)
        swap(heap[i], heap[i/2]);
}
int top() { return heap[1]; }
void pop() {
    heap[1] = heap[sz--];
    for (int i = 1; i * 2 <= sz; ) {
        int j = i * 2;
        if (j + 1 <= sz && heap[j+1] < heap[j]) j++;
        if (heap[i] <= heap[j]) break;
        swap(heap[i], heap[j]); i = j;
    }
}
```

---

## 49. 哈希表（开放寻址法）

```cpp
// 时间复杂度：期望 O(1) 查找/插入/删除
// 空间复杂度：O(N)
// INF 使用 common.md 的统一定义，此处不要重复定义
int h[N], cnt[N], val[N]; // h 存值，cnt 存出现次数

int find(int x) {
    int k = (x % N + N) % N;
    while (h[k] != INF && h[k] != x) {
        k++; if (k == N) k = 0;
    }
    return k;
}
void insert(int x) {
    int k = find(x);
    if (h[k] == INF) h[k] = x;
    cnt[k]++;
}
```

---

## 50. 基数排序

```cpp
// 时间复杂度：O(d(n+k))，d 为位数、k 为基数
// 空间复杂度：O(N)
void radixSort(int a[], int n) {
    int exp = 1;
    for (int d = 1; d <= 10; d++, exp *= 10) {
        int cnt[10] = {}, b[N];
        for (int i = 0; i < n; i++) cnt[a[i] / exp % 10]++;
        for (int i = 1; i < 10; i++) cnt[i] += cnt[i-1];
        for (int i = n - 1; i >= 0; i--) b[--cnt[a[i] / exp % 10]] = a[i];
        memcpy(a, b, sizeof(int) * n);
    }
}
```
