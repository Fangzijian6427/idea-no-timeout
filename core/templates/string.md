---
module: core/templates/string
version: 2.4.8
last_updated: 2026-12-08
topics: ["字符串哈希", "KMP", "Trie", "AC自动机", "manacher", "后缀数组", "后缀自动机", "回文树", "Z函数", "树哈希"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 12. 字符串哈希

```cpp
// 时间复杂度：O(N) 预处理, O(1) 查询
// 空间复杂度：O(N)
// 测试1: s="abcabc" -> hash(0,2)==hash(3,5)=true
// 测试2: s="ab",t="cd" -> hash(s)!=hash(t)
typedef unsigned long long ull;
const ull base = 131;
ull h[N], pw[N];

void init(const string& s) {
    int n = s.size();
    pw[0] = 1;
    rep(i, 1, n) { h[i] = h[i-1]*base + s[i-1]; pw[i] = pw[i-1]*base; }
}
ull getHash(int l, int r) { // [l, r] 0-indexed
    return h[r+1] - h[l]*pw[r-l+1];
}
```

---

## 13. KMP

```cpp
// 时间复杂度：O(N+M)
// 空间复杂度：O(M)
// 测试1: s="ababcabc", p="abc" -> 匹配位置2,5
// 测试2: s="aaaa", p="aa" -> 匹配位置0,1,2
// 求模式串 p 在文本串 s 中的所有出现位置
vector<int> kmp(const string& s, const string& p) {
    int n = s.size(), m = p.size();
    vector<int> nxt(m+1), ans;
    // 求 nxt 数组
    for(int i=1, j=0; i<m; ) {
        if(p[i]==p[j]) nxt[++i] = ++j;
        else if(j) j = nxt[j];
        else nxt[++i] = 0;
    }
    // 匹配
    for(int i=0, j=0; i<n; ) {
        if(s[i]==p[j]) { i++; j++; if(j==m) { ans.pb(i-m); j=nxt[j]; } }
        else if(j) j = nxt[j];
        else i++;
    }
    return ans;
}
```

---

## 14. Trie（字典树）

```cpp
// 时间复杂度：O(L) 插入/查询 L为字符串长度
// 空间复杂度：O(T*26) T为节点数
// 测试1: insert("abc"),insert("abd") -> search("abc")=true
// 测试2: search("abx")=false
int ch[N][26], cnt[N], tot;
void insert(const string& s) {
    int u = 0;
    for(char c : s) {
        int v = c - 'a';
        if(!ch[u][v]) ch[u][v] = ++tot;
        u = ch[u][v];
    }
    cnt[u]++;
}
int query(const string& s) {
    int u = 0;
    for(char c : s) {
        int v = c - 'a';
        if(!ch[u][v]) return 0;
        u = ch[u][v];
    }
    return cnt[u];
}
```

---

## 24. manacher（最长回文子串）

```cpp
// 时间复杂度：O(N)
// 空间复杂度：O(N)
// 测试1: s="babad" -> 最长回文子串"bab"或"aba"
// 测试2: s="cbbd" -> 最长回文子串"bb"
// 求最长回文子串长度
int manacher(const string& s) {
    string t = "#";
    for(char c : s) t += c, t += '#';
    int n = t.size();
    vector<int> p(n);
    int c = 0, r = 0, ans = 0;
    rep(i, 0, n-1) {
        if(i < r) p[i] = min(r-i, p[2*c-i]);
        while(i-p[i]-1 >= 0 && i+p[i]+1 < n && t[i-p[i]-1] == t[i+p[i]+1]) p[i]++;
        if(i+p[i] > r) { c = i; r = i+p[i]; }
        ans = max(ans, p[i]);
    }
    return ans; // 最长回文子串长度
}
```

---

## 26. AC 自动机（多模式串匹配）

```cpp
// 时间复杂度：O(Σ|p|·|Σ|) 构建，O(|s|) 匹配
// 空间复杂度：O(N)
int ch[N][26], fail[N], cnt[N], tot;
int q[N], head, tail;

void insert(const string& s) {
    int u = 0;
    for(char c : s) {
        int v = c-'a';
        if(!ch[u][v]) ch[u][v] = ++tot;
        u = ch[u][v];
    }
    cnt[u]++;
}
void build() {
    head = tail = 0;
    rep(i, 0, 25) if(ch[0][i]) q[tail++] = ch[0][i];
    while(head < tail) {
        int u = q[head++];
        cnt[u] += cnt[fail[u]];
        rep(i, 0, 25) {
            if(ch[u][i]) { fail[ch[u][i]] = ch[fail[u]][i]; q[tail++] = ch[u][i]; }
            else ch[u][i] = ch[fail[u]][i];
        }
    }
}
int query(const string& s) {
    int u = 0, res = 0;
    for(char c : s) { u = ch[u][c-'a']; res += cnt[u]; }
    return res;
}
```

---

---

## 34. 树哈希（有根树同构判断）

```cpp
// 时间复杂度：O(N log N)
// 空间复杂度：O(N)
typedef unsigned long long ull;
const ull BASE = 127, MOD = 1e18 + 9;
ull treeHash[N];
vector<int> adj[N];

ull dfs(int u, int fa) {
    vector<ull> childHash;
    for (int v : adj[u]) {
        if (v != fa) childHash.pb(dfs(v, u));
    }
    sort(all(childHash));
    ull h = 1;
    for (ull x : childHash) h = h * BASE + x;
    h = h * BASE + 2;  // 叶子标记
    return treeHash[u] = h;
}
```

---

---

## 39. 后缀数组（SA）

```cpp
// 时间复杂度：O(N log N)
// 空间复杂度：O(N)
// 测试1: s="banana" -> sa=[5,3,1,0,4,2]
// 测试2: s="aaaa" -> sa=[3,2,1,0]
// O(n log n) 倍增法
int sa[N], rk[N], tmp[N], cnt[N], height[N];
char s[N];

void buildSA(int n) {
    int m = 128;  // 字符集大小
    rep(i, 1, n) { sa[i] = i; rk[i] = s[i]; }
    for (int k = 1; k <= n; k <<= 1) {
        memset(cnt, 0, sizeof(cnt));
        rep(i, 1, n) cnt[rk[i]]++;
        rep(i, 1, m) cnt[i] += cnt[i-1];
        per(i, n, 1) tmp[cnt[rk[sa[i]]]--] = sa[i];
        memcpy(sa, tmp, sizeof(sa));
        memset(cnt, 0, sizeof(cnt));
        rep(i, 1, n) cnt[rk[i]]++;
        rep(i, 1, m) cnt[i] += cnt[i-1];
        per(i, n, 1) tmp[cnt[rk[sa[i]+k>n?0:sa[i]+k]]--] = sa[i];
        memcpy(sa, tmp, sizeof(sa));
        memcpy(tmp, rk, sizeof(rk));
        rk[sa[1]] = 1; m = 1;
        rep(i, 2, n) {
            rk[sa[i]] = (tmp[sa[i]] == tmp[sa[i-1]] && tmp[sa[i]+k>n?0:sa[i]+k] == tmp[sa[i-1]+k>n?0:sa[i-1]+k]) ? m : ++m;
        }
        if (m == n) break;
    }
}

// 求 height 数组（LCP）
void getHeight(int n) {
    int k = 0;
    rep(i, 1, n) {
        if (k) k--;
        int j = sa[rk[i]-1];
        while (s[i+k] == s[j+k]) k++;
        height[rk[i]] = k;
    }
}
```

---

---

## 40. 后缀自动机（SAM）

```cpp
// 时间复杂度：O(N)
// 空间复杂度：O(N*|Σ|)
// 测试1: s="abc" -> 子串数=6
// 测试2: s="aaaa" -> 不同子串数=4
// 每个状态表示一组 endpos 相同的子串
struct State {
    int len, link;
    map<int, int> next;
} st[N * 2];
int last, sz;

void sam_init() { st[0].len = 0; st[0].link = -1; last = 0; sz = 1; }

void sam_extend(int c) {
    int cur = sz++;
    st[cur].len = st[last].len + 1;
    int p = last;
    while (p != -1 && !st[p].next.count(c)) {
        st[p].next[c] = cur;
        p = st[p].link;
    }
    if (p == -1) {
        st[cur].link = 0;
    } else {
        int q = st[p].next[c];
        if (st[p].len + 1 == st[q].len) {
            st[cur].link = q;
        } else {
            int clone = sz++;
            st[clone] = st[q];
            st[clone].len = st[p].len + 1;
            while (p != -1 && st[p].next[c] == q) {
                st[p].next[c] = clone;
                p = st[p].link;
            }
            st[q].link = st[cur].link = clone;
        }
    }
    last = cur;
}
```

---

---

## 41. 回文树（PAM）

```cpp
// 时间复杂度：O(N)
// 空间复杂度：O(N*|Σ|)
// 测试1: s="abba" -> 回文子串["a","b","bb","abba"]
// 测试2: s="abc" -> 3个单字符回文
// 两种节点：长度为奇数/偶数的回文串
struct PAM {
    int len[N], link[N], next[N][26], cnt[N];
    int s[N], n, last, sz, tot;
    int nodeLen[N];  // nodeLen[i] = 第 i 个节点表示的回文串长度

    void init() {
        s[0] = -1; n = 0; last = 1; sz = 2;
        len[0] = 0; len[1] = -1; link[0] = link[1] = 0;
        memset(next[0], 0, sizeof(next[0]));
        memset(next[1], 0, sizeof(next[1]));
    }

    int getLink(int x) {
        while (s[n - len[x] - 1] != s[n]) x = link[x];
        return x;
    }

    void extend(int c) {
        s[++n] = c;
        int cur = getLink(last);
        if (!next[cur][c]) {
            int now = sz++;
            len[now] = len[cur] + 2;
            memset(next[now], 0, sizeof(next[now]));
            link[now] = next[getLink(link[cur])][c];
            cnt[now] = 1;
            next[cur][c] = now;
        } else {
            cnt[next[cur][c]]++;
        }
        last = next[cur][c];
    }
};
```

---

---

## 42. Z 函数（扩展 KMP）

```cpp
// 时间复杂度：O(N+M)
// 空间复杂度：O(M)
// 测试1: s="ababcabc", p="abc" -> 匹配位置2,5
// 测试2: s="aaaa", p="aa" -> 匹配位置0,1,2
// z[i] = s 和 s[i..n-1] 的最长公共前缀长度
vector<int> zFunction(const string& s) {
    int n = s.size();
    vector<int> z(n, 0);
    z[0] = n;
    int l = 0, r = 0;
    rep(i, 1, n-1) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) { l = i; r = i + z[i]; }
    }
    return z;
}

// 求 p 在 s 中的所有匹配位置
vector<int> zMatch(const string& s, const string& p) {
    string t = p + "#" + s;
    vector<int> z = zFunction(t);
    vector<int> ans;
    int len = p.size();
    rep(i, len+1, (int)z.size()-1) {
        if (z[i] >= len) ans.pb(i - len - 1);
    }
    return ans;
}
```

---
