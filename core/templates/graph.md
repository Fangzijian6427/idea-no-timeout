---
module: core/templates/graph
version: 2.4.8
last_updated: 2026-12-08
topics: ["Dijkstra", "SPFA", "Kruskal", "LCA", "Tarjan", "Dinic", "匈牙利算法", "点分治", "虚树", "双连通分量", "差分约束"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 7. Dijkstra（堆优化）

```cpp
// 时间复杂度：O((V+E) log V) 堆优化
// 空间复杂度：O(V+E)
// 测试1: 3节点线图 0->1(5),1->2(3) -> dist[2]=8
// 测试2: 三角形图 各边权1 -> dist[1]=1,dist[2]=1
struct Edge { int to, w; };
vector<Edge> adj[N];
ll dist[N]; bool vis[N];

void dijkstra(int s) {
    memset(dist, 0x3f, sizeof(dist));
    dist[s] = 0;
    priority_queue<pll, vector<pll>, greater<pll>> pq;
    pq.push({0, s});
    while(!pq.empty()) {
        pll cur = pq.top(); pq.pop();
        ll d = cur.first;
        int u = cur.second;
        if(vis[u]) continue; vis[u] = true;
        for(auto& e : adj[u]) {
            if(dist[e.to] > d + e.w) {
                dist[e.to] = d + e.w;
                pq.push({dist[e.to], e.to});
            }
        }
    }
}
```

---

## 8. SPFA（检测负环）

```cpp
// 时间复杂度：O(VE) 最坏, 平均O(E)
// 空间复杂度：O(V+E)
// 测试1: 负权边图 -> 正确最短距离
// 测试2: 无负环图 -> 检测通过
ll dist[N]; int cnt[N]; bool inq[N];
bool spfa(int s) {
    memset(dist, 0x3f, sizeof(dist));
    dist[s] = 0; queue<int> q; q.push(s); inq[s] = true;
    while(!q.empty()) {
        int u = q.front(); q.pop(); inq[u] = false;
        for(auto& e : adj[u]) {
            if(dist[e.to] > dist[u] + e.w) {
                dist[e.to] = dist[u] + e.w;
                cnt[e.to] = cnt[u] + 1;
                if(cnt[e.to] >= n) return true; // 负环
                if(!inq[e.to]) { q.push(e.to); inq[e.to] = true; }
            }
        }
    }
    return false;
}
```

---

## 9. Kruskal（最小生成树）

```cpp
// 时间复杂度：O(E log E)
// 空间复杂度：O(V+E)
// 测试1: 三角形各边权1,2,3 -> MST=3
// 测试2: 四边形最小生成树 -> 正确权和
struct Edge { int u, v, w; } edge[M];
bool cmp(Edge a, Edge b) { return a.w < b.w; }

int kruskal(int m) {
    sort(edge+1, edge+m+1, cmp);
    dsu.init(n); int cnt = 0, ans = 0;
    rep(i, 1, m) {
        if(dsu.merge(edge[i].u, edge[i].v)) {
            ans += edge[i].w;
            if(++cnt == n-1) break;
        }
    }
    return ans;
}
```

---

## 10. LCA（倍增）

```cpp
// 时间复杂度：O(log N) 倍增法
// 空间复杂度：O(N log N)
// 测试1: 树 0-1-2 -> lca(0,2)=0
// 测试2: 二叉树 0为根,1和2为叶子 -> lca(1,2)=0
int dep[N], fa[N][20];
void bfs(int root) {
    queue<int> q; q.push(root);
    dep[root] = 1;
    while(!q.empty()) {
        int u = q.front(); q.pop();
        for(int v : adj[u]) if(v != fa[u][0]) {
            fa[v][0] = u; dep[v] = dep[u] + 1;
            rep(j, 1, 19) fa[v][j] = fa[fa[v][j-1]][j-1];
            q.push(v);
        }
    }
}
int lca(int u, int v) {
    if(dep[u] < dep[v]) swap(u, v);
    per(i, 19, 0) if(dep[fa[u][i]] >= dep[v]) u = fa[u][i];
    if(u == v) return u;
    per(i, 19, 0) if(fa[u][i] != fa[v][i]) { u=fa[u][i]; v=fa[v][i]; }
    return fa[u][0];
}
```

---

## 11. Tarjan（强连通分量）

```cpp
// 时间复杂度：O(V+E)
// 空间复杂度：O(V)
// 测试1: 三角形图 -> SCC计数=1
// 测试2: 两个孤立强连通 -> SCC计数=2
int dfn[N], low[N], stk[N], top, cnt, scc[N], scc_cnt;
bool ins[N];

void tarjan(int u) {
    dfn[u] = low[u] = ++cnt;
    stk[++top] = u; ins[u] = true;
    for(int v : adj[u]) {
        if(!dfn[v]) { tarjan(v); low[u] = min(low[u], low[v]); }
        else if(ins[v]) low[u] = min(low[u], dfn[v]);
    }
    if(dfn[u] == low[u]) {
        scc_cnt++;
        int v;
        do { v = stk[top--]; ins[v] = false; scc[v] = scc_cnt; } while(v != u);
    }
}
```

---

## 20. Dinic（最大流）

```cpp
// 时间复杂度：O(E * sqrt(V)) 二分图
// 空间复杂度：O(V+E)
// 测试1: 简单源-汇图 容量1 -> max_flow=1
// 测试2: 双路径图 容量分别为2和3 -> max_flow=5
struct Edge { int to, cap, rev; };
vector<Edge> adj[N];
int level[N], iter[N];

void addEdge(int u, int v, int cap) {
    adj[u].push_back({v, cap, (int)adj[v].size()});
    adj[v].push_back({u, 0, (int)adj[u].size()-1});
}
bool bfs(int s, int t) {
    memset(level, -1, sizeof(level));
    queue<int> q; level[s] = 0; q.push(s);
    while(!q.empty()) {
        int u = q.front(); q.pop();
        for(auto& e : adj[u])
            if(e.cap > 0 && level[e.to] < 0)
                level[e.to] = level[u]+1, q.push(e.to);
    }
    return level[t] >= 0;
}
int dfs(int u, int t, int f) {
    if(u == t) return f;
    for(int &i = iter[u]; i < adj[u].size(); i++) {
        Edge& e = adj[u][i];
        if(e.cap > 0 && level[e.to] == level[u]+1) {
            int d = dfs(e.to, t, min(f, e.cap));
            if(d > 0) { e.cap -= d; adj[e.to][e.rev].cap += d; return d; }
        }
    }
    return 0;
}
int maxFlow(int s, int t) {
    int flow = 0;
    while(bfs(s, t)) { memset(iter, 0, sizeof(iter)); int d; while((d=dfs(s,t,INF))>0) flow+=d; }
    return flow;
}
```

---

## 21. 匈牙利算法（二分图匹配）

```cpp
// 时间复杂度：O(VE)
// 空间复杂度：O(V+E)
// 测试1: 二分图 n=3,m=3 -> 最大匹配
// 测试2: 完全二分图 -> 最大匹配=min(n,m)
int match[N]; bool vis[N];
bool dfs(int u) {
    for(int v : adj[u]) {
        if(vis[v]) continue; vis[v] = true;
        if(!match[v] || dfs(match[v])) { match[v] = u; return true; }
    }
    return false;
}
int hungarian(int n) {
    int ans = 0;
    rep(u, 1, n) { memset(vis, false, sizeof(vis)); if(dfs(u)) ans++; }
    return ans;
}
```

---

## 30. 双连通分量（割点与桥）

```cpp
// 时间复杂度：O(N+M)
// 空间复杂度：O(N)
int dfn[N], low[N], timer;
bool isCut[N];
vector<pii> bridges;

void tarjan(int u, int fa) {
    dfn[u] = low[u] = ++timer;
    int child = 0;
    for (int i = head[u]; i; i = edge[i].nxt) {
        int v = edge[i].to;
        if (!dfn[v]) {
            child++;
            tarjan(v, u);
            low[u] = min(low[u], low[v]);
            if (low[v] > dfn[u]) bridges.pb({u, v});  // 桥
            if (fa == 0 && child > 1) isCut[u] = true;       // 根节点割点
            if (fa != 0 && low[v] >= dfn[u]) isCut[u] = true; // 非根割点
        } else if (v != fa) {
            low[u] = min(low[u], dfn[v]);
        }
    }
}
```

---

---

## 31. 差分约束

```cpp
// 时间复杂度：O(NM) 最坏（SPFA 实现）
// 空间复杂度：O(N)
// 不等式 xi - xj <= c => 建边 j -> i，权值为 c
// 求最大值：建超级源点连 0 权边，跑最长路（SPFA）
// 求最小值：建超级源点连 0 权边，跑最短路（SPFA）
ll dist[N]; int cnt[N]; bool inq[N];

bool spfa(int s, int n) {
    memset(dist, -0x3f, sizeof(dist));
    dist[s] = 0; queue<int> q; q.push(s); inq[s] = true;
    while (!q.empty()) {
        int u = q.front(); q.pop(); inq[u] = false;
        for (int i = head[u]; i; i = edge[i].nxt) {
            int v = edge[i].to, w = edge[i].w;
            if (dist[u] + w > dist[v]) {
                dist[v] = dist[u] + w;
                if (!inq[v]) { inq[v] = true; q.push(v); cnt[v]++; }
                if (cnt[v] > n) return false;  // 正环，无解
            }
        }
    }
    return true;
}
```

---

---

## 37. 虚树

```cpp
// 时间复杂度：O(K log K) K为关键点数量
// 空间复杂度：O(N+K)
// 测试1: 关键点{2,5,7} -> 正确虚树结构
// 测试2: 单关键点 -> 虚树仅含该点和根
int dfn[N], timer;
vector<int> vt;
vector<int> adj2[N];

bool cmp(int a, int b) { return dfn[a] < dfn[b]; }

void buildVirtualTree(vector<int> &key) {
    sort(all(key), cmp);
    vt.clear();
    for (int x : key) {
        if (!vt.empty()) {
            int lca = getLCA(vt.back(), x);
            if (lca != vt.back()) {
                while (vt.size() >= 2 && dfn[vt[vt.size()-2]] >= dfn[lca]) {
                    adj2[vt[vt.size()-2]].pb(vt.back());
                    vt.pop_back();
                }
                if (vt.back() != lca) {
                    adj2[lca].pb(vt.back());
                    vt.pop_back();
                    vt.pb(lca);
                }
            }
        }
        vt.pb(x);
    }
    rep(i, 0, (int)vt.size()-2) adj2[vt[i]].pb(vt[i+1]);
}
```

---

---

## 44. 点分治

```cpp
// 时间复杂度：O(N log N)
// 空间复杂度：O(N)
// 测试1: 树路径统计 -> 正确计数
// 测试2: 距离≤K的点对计数
int sz[N], maxPart[N], root, totalSize;
bool removed[N];
ll ans;

void getSize(int u, int fa) {
    sz[u] = 1; maxPart[u] = 0;
    for (int v : adj[u]) {
        if (v == fa || removed[v]) continue;
        getSize(v, u);
        sz[u] += sz[v];
        maxPart[u] = max(maxPart[u], sz[v]);
    }
    maxPart[u] = max(maxPart[u], totalSize - sz[u]);
    if (maxPart[u] < maxPart[root]) root = u;
}

// 计算经过 u 的路径贡献
void calc(int u, int fa, int depth, ll cur) {
    // 对 cur 做统计（具体逻辑因题而异）
    for (int v : adj[u]) {
        if (v == fa || removed[v]) continue;
        calc(v, u, depth + 1, cur + /* 边权 */);
    }
}

void solve(int u) {
    removed[u] = true;
    calc(u, 0, 0, 0);  // 统计经过重心的路径
    for (int v : adj[u]) {
        if (removed[v]) continue;
        totalSize = sz[v]; root = 0;
        getSize(v, 0); getSize(root, 0);
        solve(root);  // 递归处理每个子树
    }
}

// 调用入口
// totalSize = n; root = 0;
// getSize(1, 0); root = 0;
// getSize(1, 0);
// solve(root);
```

---
