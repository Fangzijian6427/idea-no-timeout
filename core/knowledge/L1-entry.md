---
module: core/knowledge/L1-entry
version: 2.4.8
last_updated: 2026-12-08
topics: ["模拟", "枚举", "排序", "简单数据结构"]
---

# OI 知识点完整体系

> 本文件是信息学竞赛知识点体系的一级，每个条目给出识别特征、核心概念与推荐练习；完整实现统一放在 `core/templates/`，条目内的链接可直接跳转。

---

## L1 入门基础（CSP-J 入门）

### 1.1 C++ 基础语法

**识别特征**：所有题目的基础，需要掌握基本输入输出和语法结构。

**核心内容**：
- 变量类型：int, long long, double, bool, char, string
- 运算符：算术、关系、逻辑、位运算
- 控制结构：if-else, switch, for, while, do-while
- 数组：一维数组、二维数组、字符数组
- 函数：参数传递（值传递、引用传递）、递归函数
- 结构体 struct

**推荐练习**：
- P1001 A+B Problem - 入门
- P1002 过河卒 - 入门
- P1421 小玉买文具 - 入门
- P1422 小玉家的电费 - 入门

### 1.2 模拟

**识别特征**：题目描述了一个明确的过程，要求按照规则一步步执行，没有复杂算法。

**核心概念**：按照题目描述直接模拟过程，不涉及复杂算法。

**关键技巧**：
- 仔细阅读题目，不要遗漏细节
- 注意边界条件
- 模拟时间/日期问题要小心闰年、进位

**推荐练习**：
- P1008 三连击 - 入门
- P1014 Cantor 表 - 普及/提高-
- P1036 选数 - 普及/提高-
- P1067 多项式输出 - 普及-
- P1308 统计单词数 - 普及-

### 1.3 枚举

**识别特征**：数据范围较小（n ≤ 20~30），可以穷举所有可能的情况。

**核心概念**：穷举所有可能的情况，逐一验证。

**关键技巧**：
- 确定枚举范围（上下界）
- 剪枝：提前排除不可能的情况
- 枚举顺序优化

**推荐练习**：
- P1046 陶陶摘苹果 - 入门
- P1075 质因数分解 - 普及/提高-
- P1149 火柴棒等式 - 普及/提高-
- P1618 三连击（升级版） - 普及-

### 1.4 排序

**识别特征**：需要将数据按特定顺序排列，或利用有序性解决问题。

**核心概念**：将数据按特定顺序排列。

**算法分类**：

| 算法 | 平均复杂度 | 最坏复杂度 | 稳定性 | 适用场景 |
|------|-----------|-----------|--------|----------|
| 冒泡排序 | O(n ^ 2) | O(n ^ 2) | 稳定 | 教学/小数据 |
| 选择排序 | O(n ^ 2) | O(n ^ 2) | 不稳定 | 教学 |
| 插入排序 | O(n ^ 2) | O(n ^ 2) | 稳定 | 基本有序数据 |
| 归并排序 | O(n log n) | O(n log n) | 稳定 | 通用 |
| 快速排序 | O(n log n) | O(n ^ 2) | 不稳定 | 通用（平均最快） |
| 堆排序 | O(n log n) | O(n log n) | 不稳定 | Top-K 问题 |
| 计数排序 | O(n+k) | O(n+k) | 稳定 | 数据范围小 |
| 基数排序 | O(d(n+k)) | O(d(n+k)) | 稳定 | 多关键字排序 |

**STL 排序**：
```cpp
sort(a, a + n);                           // 升序
sort(a, a + n, greater<int>());           // 降序
sort(a, a + n, [](int x, int y) {        // 自定义比较
    return x % 10 < y % 10;
});
```

**推荐练习**：
- P1177 【模板】快速排序 - 普及+/提高
- P1271 【深基9.例1】选举投票 - 普及/提高-
- P1093 [NOIP2007 普及组] 奖学金 - 普及/提高-
- P1104 生日 - 普及/提高-

### 1.5 二分查找

**识别特征**：在有序序列中查找，或答案具有单调性可以二分验证。

**核心概念**：在有序序列中，每次排除一半的搜索范围。

**模板**：
```cpp
// 整数二分 - 查找第一个 >= x 的位置
int lower_bound(int a[], int n, int x) {
    int lo = 0, hi = n;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (a[mid] >= x) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}

// 二分答案
bool check(int mid);  // 判断答案是否可行
int lo = 1, hi = 1e9, ans = -1;
while (lo <= hi) {
    int mid = (lo + hi) / 2;
    if (check(mid)) { ans = mid; hi = mid - 1; }
    else lo = mid + 1;
}
```

**推荐练习**：
- P2249 查找 - 普及/提高-
- P1678 烦恼的高考志愿 - 普及/提高-
- P2678 跳石头 - 普及+/提高
- P1182 数列分段 Section II - 普及+/提高
- P2440 木材加工 - 普及+/提高

### 1.6 高精度运算

**识别特征**：数据范围超过 long long，如 n ≤ 10 ^ 1000，需要用字符串或数组存储大整数。

**核心概念**：当数据范围超出内置整数类型的表示范围时，用字符串或数组模拟手算过程来实现加减乘除。

**模板代码**：
```cpp
// 高精度加法（两个正整数）
vector<int> add(vector<int> &A, vector<int> &B) {
    vector<int> C;
    int t = 0;
    for (int i = 0; i < A.size() || i < B.size(); i++) {
        if (i < A.size()) t += A[i];
        if (i < B.size()) t += B[i];
        C.push_back(t % 10);
        t /= 10;
    }
    if (t) C.push_back(t);
    return C;
}

// 高精度乘法（高精度 × 低精度）
vector<int> mul(vector<int> &A, int b) {
    vector<int> C;
    int t = 0;
    for (int i = 0; i < A.size() || t; i++) {
        if (i < A.size()) t += A[i] * b;
        C.push_back(t % 10);
        t /= 10;
    }
    return C;
}

// 高精度除法（高精度 ÷ 低精度）
vector<int> div(vector<int> &A, int b, int &r) {
    vector<int> C;
    r = 0;
    for (int i = A.size() - 1; i >= 0; i--) {
        r = r * 10 + A[i];
        C.push_back(r / b);
        r %= b;
    }
    reverse(C.begin(), C.end());
    while (C.size() > 1 && C.back() == 0) C.pop_back();
    return C;
}
```

**推荐练习**：
- P1601 A+B Problem（高精） - 普及/提高-
- P1303 A*B Problem - 普及+/提高
- P1009 阶乘之和 - 普及+/提高
- P1255 数楼梯 - 普及+/提高

---

**相关**：[L0 零基础前置](L0-basics.md) · [L2 普及进阶](L2-popularization.md)
**前置**：[L0 零基础前置](L0-basics.md)
**进阶**：[L2 普及进阶](L2-popularization.md)
