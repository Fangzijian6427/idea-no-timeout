---
module: core/knowledge/L0-basics
version: 2.4.8
last_updated: 2026-12-08
topics: ["C++ 语法入门"]
---

# OI 知识点完整体系

> 本文件是信息学竞赛知识点体系的一级，每个条目给出识别特征、核心概念与推荐练习；完整实现统一放在 `core/templates/`，条目内的链接可直接跳转。

---

## L0 零基础前置（入门前）

> 以下内容来自 CCF 信息学奥赛 2025 新版入门篇，适合零基础学生。

### 0.1 C++ 程序基本结构

**识别特征**：学生第一次接触编程，需要理解程序的基本组成。

**核心内容**：
- 头文件：`#include <iostream>`（输入输出流）、`#include <cstdio>`（scanf/printf）、`#include <cmath>`（数学函数）、`#include <iomanip>`（格式控制）、`#include <cstring>`（字符数组函数）、`#include <string>`（string 类）、`#include <fstream>`（文件流）
- 名字空间：`using namespace std;`
- 主函数：`int main() { ... return 0; }`
- 编译与运行：修改程序后必须重新编译；每个程序只能有一个 main 函数

### 0.2 数据类型详解

**识别特征**：选择变量类型、处理数据溢出时需要参考。

**数据类型表**：

| 类型 | 标识符 | 字节数 | 取值范围 |
|------|--------|--------|----------|
| 短整型 | short | 2 | -32768~32767 |
| 整型 | int | 4 | -2 ^ 31~2 ^ 31-1 |
| 长整型 | long long | 8 | -2 ^ 63~2 ^ 63-1 |
| 单精度浮点 | float | 4 | 约 7 位有效数字 |
| 双精度浮点 | double | 8 | 约 15 位有效数字 |
| 高精度浮点 | long double | 12 | 约 19 位有效数字 |
| 字符型 | char | 1 | -128~127 |
| 布尔型 | bool | 1 | 0 或 1 |

**关键知识点**：
- 自动类型转换方向：char(short) → int(long) → float → double
- 强制类型转换：`(double)a` 或 `int(x)`
- 数据溢出不报错：超出范围时编译和运行都不报错，但结果错误
- sizeof 运算符：`sizeof(int)` 返回 4

### 0.3 输入输出详解

**识别特征**：处理输入输出格式问题时需要参考。

**cin/cout**：
- cin 以空格、TAB、回车作为分隔符，不能直接读取空格给字符变量
- cout 输出流方式：`cout << 项目1 << 项目2 << ...;`
- 格式控制：`fixed << setprecision(n)` 需 `#include <iomanip>`

**scanf/printf**：
- scanf 必须用 `&` 取地址符：`scanf("%d", &a)`
- scanf 没有精度控制：`scanf("%5.2f", &a)` 是非法的
- printf 格式符：`%d`(整数)、`%lld`(long long)、`%f`(实数)、`%c`(字符)、`%s`(字符串)、`%o`(八进制)、`%x`(十六进制)
- scanf/printf 比 cin/cout 效率更高，适合大数据量

**字符串输入**：
- `getline(cin, s)`：读取含空格的 string
- `gets(a)`：读取含空格的字符数组（已弃用，可用 `fgets` 替代）

### 0.4 数学函数

**识别特征**：需要使用数学运算时参考。

| 函数 | 功能 | 头文件 |
|------|------|--------|
| sqrt(x) | 平方根 | cmath |
| fabs(x) | 绝对值（浮点） | cmath |
| floor(x) | 下取整 | cmath |
| ceil(x) | 上取整 | cmath |
| pow(x, n) | x 的 n 次方 | cmath |
| log(x) | 自然对数 | cmath |
| abs(x) | 绝对值（整数） | cstdlib |

**向上取整技巧**：`(a + b - 1) / b` 或 `ceil((double)a / b)`

---

**相关**：[L1 入门基础](L1-entry.md)
**前置**：无（零基础起点）
**进阶**：[L1 入门基础](L1-entry.md)
