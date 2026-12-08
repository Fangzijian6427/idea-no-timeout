---
module: core/templates/common
version: 2.4.8
last_updated: 2026-12-08
topics: ["头文件", "宏定义", "类型别名"]
---

# 通用头文件与宏定义

`core/templates/` 下所有模板共用这一套头文件与宏定义，本节是唯一来源，改动只需在这里进行。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
typedef unsigned long long ull;
typedef pair<int, int> pii;
typedef pair<ll, ll> pll;
typedef vector<int> vi;
typedef vector<ll> vl;
#define rep(i, a, b) for (int i = (a); i <= (b); i++)
#define per(i, a, b) for (int i = (a); i >= (b); i--)
#define all(x) (x).begin(), (x).end()
#define sz(x) ((int)(x).size())
#define pb push_back
#define mp make_pair
#define fi first
#define se second
const int INF = 0x3f3f3f3f;
const ll LINF = 0x3f3f3f3f3f3f3f3fLL;
const int MOD = 1e9 + 7;
const int N = 100010;  // 根据题目调整
```

## 使用说明

- 数组大小 `N`、取模常数 `MOD` 按题目调整；题目给定时限很近时，把 `N` 改小以减少清零开销。
- `rep` / `per` 约定为闭区间，`rep(i, 1, n)` 表示 `i = 1 ..= n`。
- 模板默认下标从 1 开始；个别模板（如树状数组、Treap）在正文中标注了下标约定，复制时注意对齐。
- 单文件提交时，把本节代码放在模板代码之前即可编译运行。

## 与其他文件的关系

- 模板索引见 [README.md](README.md)。
- 入门级题目不需要这套宏，直接使用 `core/knowledge/L0` 与 `L1` 中的直白写法更合适。
