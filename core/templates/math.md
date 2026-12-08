---
module: core/templates/math
version: 2.4.8
last_updated: 2026-12-08
topics: ["快速幂", "逆元", "欧拉筛", "扩展欧几里得", "高精度", "矩阵快速幂", "CRT", "线性基", "NTT", "高斯消元", "三分法"]
---

# OI 常用算法模板速查手册

> 本文档提供 OI 竞赛中常用的算法模板代码。使用前请根据题目调整数组大小、数据类型、下标范围和初始化逻辑。

---

## 通用头文件与宏定义

所有模板都基于同一套头文件、类型别名与宏定义，统一维护在 [common.md](common.md)。单独复制某个模板时，请连同该头文件一起复制。

---

## 15. 快速幂 + 逆元

```cpp
// 时间复杂度：O(log B)
// 空间复杂度：O(1)
// 测试1: pow(2,10,1000) = 24
// 测试2: pow(3,5,100) = 43
// 测试3: pow(5,0,100) = 1
ll qpow(ll a, ll b, ll mod) {
    ll res = 1;
    while(b) { if(b&1) res=res*a%mod; a=a*a%mod; b>>=1; }
    return res;
}
ll inv(ll a, ll mod) { return qpow(a, mod-2, mod); } // mod 必须是质数
```

---

## 16. 欧拉筛（线性筛）

```cpp
// 时间复杂度：O(N)
// 空间复杂度：O(N)
// 测试1: sieve(10) -> [2,3,5,7]
// 测试2: sieve(20) -> [2,3,5,7,11,13,17,19]
int primes[N], cnt;
bool notPrime[N];
void sieve(int n) {
    rep(i, 2, n) {
        if(!notPrime[i]) primes[++cnt] = i;
        for(int j=1; j<=cnt && i*primes[j]<=n; j++) {
            notPrime[i*primes[j]] = true;
            if(i % primes[j] == 0) break;
        }
    }
}
```

---

## 17. 扩展欧几里得

```cpp
// 时间复杂度：O(log min(a,b))
// 空间复杂度：O(1)
// 测试1: exgcd(3,5) -> x=2,y=-1 (3*2+5*(-1)=1)
// 测试2: exgcd(6,9) -> gcd=3
ll exgcd(ll a, ll b, ll &x, ll &y) {
    if(!b) { x=1; y=0; return a; }
    ll d = exgcd(b, a%b, y, x);
    y -= a/b*x;
    return d;
}
```

---

## 18. 高精度（加减乘）

```cpp
// 时间复杂度：O(L) 其中L为数字位数
// 空间复杂度：O(L)
// 测试1: add("123","456") = "579"
// 测试2: mul("12","34") = "408"
struct Big {
    vector<int> d;
    Big() { d.push_back(0); }
    Big(string s) {
        d.resize(s.size());
        per(i, s.size()-1, 0) d[s.size()-1-i] = s[i]-'0';
    }
    Big operator+(const Big& b) const {
        Big c; c.d.clear();
        int carry = 0;
        for(int i=0; i<max(d.size(),b.d.size()) || carry; i++) {
            int sum = carry;
            if(i<d.size()) sum += d[i];
            if(i<b.d.size()) sum += b.d[i];
            c.d.pb(sum % 10);
            carry = sum / 10;
        }
        return c;
    }
    Big operator*(const Big& b) const {
        Big c; c.d.assign(d.size()+b.d.size(), 0);
        rep(i, 0, d.size()-1) rep(j, 0, b.d.size()-1) {
            c.d[i+j] += d[i]*b.d[j];
            c.d[i+j+1] += c.d[i+j]/10;
            c.d[i+j] %= 10;
        }
        while(c.d.size()>1 && c.d.back()==0) c.d.pop_back();
        return c;
    }
    void print() { per(i, d.size()-1, 0) printf("%d", d[i]); }
};
```

---

## 19. 矩阵快速幂

```cpp
// 时间复杂度：O(log B)
// 空间复杂度：O(1)
// 测试1: 2 阶斐波那契转移矩阵 [[1,1],[1,0]] 的 10 次幂 -> [[89,55],[55,34]]
// 测试2: 单位矩阵求任意次幂 -> 仍为单位矩阵
// 测试3: 任意矩阵求 0 次幂 -> 对应阶数的单位矩阵
struct Matrix {
    int n; vector<vector<ll>> a;
    Matrix(int n) : n(n), a(n, vector<ll>(n)) {}
    Matrix operator*(const Matrix& b) const {
        Matrix c(n);
        rep(i,0,n-1) rep(j,0,n-1) rep(k,0,n-1)
            c.a[i][j] = (c.a[i][j] + a[i][k]*b.a[k][j]) % MOD;
        return c;
    }
};
Matrix qpow(Matrix a, ll b) {
    int n = a.n;
    Matrix res(n);
    rep(i,0,n-1) res.a[i][i] = 1; // 单位矩阵
    while(b) { if(b&1) res=res*a; a=a*a; b>>=1; }
    return res;
}
```

---

## 25. 线性基（异或空间）

```cpp
// 时间复杂度：O(B^2) B为位数
// 空间复杂度：O(B)
// 测试1: [1,2,3] -> 最大异或和=3
// 测试2: 求第k小异或和
struct LB {
    ll b[64];
    void init() { memset(b, 0, sizeof(b)); }
    bool insert(ll x) {
        per(i, 62, 0) if((x>>i)&1) {
            if(b[i]) x ^= b[i];
            else { b[i] = x; return true; }
        }
        return false;
    }
    ll queryMax() {
        ll res = 0;
        per(i, 62, 0) res = max(res, res ^ b[i]);
        return res;
    }
};
```

---

## 28. NTT（快速数论变换）

```cpp
// 时间复杂度：O(N log N)
// 空间复杂度：O(N)
// 测试1: 多项式乘法 [1,2,3]*[4,5] -> [4,13,22,15]
// 测试2: 大数乘法加速
// NTT 要求模数形如 c * 2^k + 1。本模板固定使用 998244353（原根 3，最大变换长度 2^23），
// 与 common.md 中的 MOD = 1e9 + 7 不同，切勿混用；故此处使用独立的 NTT_MOD。
const int NTT_MOD = 998244353;
const int G = 3, Gi = 332748118;  // 模 998244353 的原根及其逆元

ll qpow(ll a, ll b) {
    ll res = 1;
    while(b) { if(b&1) res = res * a % NTT_MOD; a = a * a % NTT_MOD; b >>= 1; }
    return res;
}

void ntt(vector<ll>& a, int inv) {
    int n = a.size();
    for(int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for(; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if(i < j) swap(a[i], a[j]);
    }
    for(int len = 2; len <= n; len <<= 1) {
        ll wn = qpow(inv == 1 ? G : Gi, (NTT_MOD-1)/len);
        for(int i = 0; i < n; i += len) {
            ll w = 1;
            for(int j = 0; j < len/2; j++) {
                ll u = a[i+j], v = a[i+j+len/2] * w % NTT_MOD;
                a[i+j] = (u + v) % NTT_MOD;
                a[i+j+len/2] = (u - v + NTT_MOD) % NTT_MOD;
                w = w * wn % NTT_MOD;
            }
        }
    }
    if(inv == -1) {
        ll inv_n = qpow(n, NTT_MOD-2);
        for(ll& x : a) x = x * inv_n % NTT_MOD;
    }
}

vector<ll> mul(vector<ll> a, vector<ll> b) {
    int n = 1;
    while(n < a.size() + b.size()) n <<= 1;
    a.resize(n); b.resize(n);
    ntt(a, 1); ntt(b, 1);
    for(int i = 0; i < n; i++) a[i] = a[i] * b[i] % NTT_MOD;
    ntt(a, -1);
    return a;
}
```

---

---

## 38. 中国剩余定理（CRT）

```cpp
// 时间复杂度：O(K log M)
// 空间复杂度：O(K)
// 测试1: x≡2(mod3),x≡3(mod5) -> x=8(mod15)
// 测试2: x≡1(mod2),x≡2(mod3),x≡3(mod5) -> x=53(mod30)
// 求解 x ≡ a[i] (mod m[i])，m[i] 两两互质
// 返回最小非负解，无解返回 -1
ll CRT(int n, ll a[], ll m[]) {
    ll M = 1, res = 0;
    rep(i, 0, n-1) M *= m[i];
    rep(i, 0, n-1) {
        ll Mi = M / m[i];
        ll inv = qpow(Mi, m[i]-2, m[i]);  // Mi * inv ≡ 1 (mod m[i])
        res = (res + a[i] * Mi % M * inv % M) % M;
    }
    return (res + M) % M;
}

// 扩展 CRT（m[i] 不一定互质）
ll exCRT(int n, ll a[], ll m[]) {
    ll x = a[0], mod = m[0];
    rep(i, 1, n-1) {
        ll c = ((a[i] - x) % m[i] + m[i]) % m[i];
        ll g, p, q;
        g = exgcd(mod, m[i], p, q);  // 扩展欧几里得
        if (c % g != 0) return -1;   // 无解
        ll t = m[i] / g;
        p = p * (c / g) % t;
        x = x + mod * p;
        mod = mod * t;
        x = (x % mod + mod) % mod;
    }
    return x;
}
```

---

---

## 51. 高斯消元法

```cpp
// 时间复杂度：O(N^3)
// 空间复杂度：O(N^2)
// 测试1: 2x+y=5, x+2y=4 -> x=2,y=1
// 测试2: 奇异矩阵检测
const int MAXN = 110;
double a[MAXN][MAXN], x[MAXN];
// 增广矩阵 a[i][0..n-1] 为系数，a[i][n] 为常数项
bool gauss(int n) {
    for (int i = 0; i < n; i++) {
        int r = i;
        for (int j = i + 1; j < n; j++)
            if (fabs(a[j][i]) > fabs(a[r][i])) r = j;
        if (fabs(a[r][i]) < 1e-9) return false; // 无唯一解
        swap(a[i], a[r]);
        for (int j = i + 1; j < n; j++) {
            double t = a[j][i] / a[i][i];
            for (int k = i; k <= n; k++) a[j][k] -= t * a[i][k];
        }
    }
    for (int i = n - 1; i >= 0; i--) {
        for (int j = i + 1; j < n; j++) a[i][n] -= a[i][j] * x[j];
        x[i] = a[i][n] / a[i][i];
    }
    return true;
}
```

---

## 52. 三分法（求单峰函数极值）

```cpp
// 时间复杂度：O(迭代次数)，默认 100 次
// 空间复杂度：O(N)
// 求单峰函数 f(x) 在 [l, r] 上的最大值点
double l = -1e6, r = 1e6;
for (int i = 0; i < 100; i++) { // 100 次足够精确
    double m1 = l + (r - l) / 3;
    double m2 = r - (r - l) / 3;
    if (f(m1) < f(m2)) l = m1;
    else r = m2;
}
double ans = f(l); // l 和 r 此时非常接近
```
