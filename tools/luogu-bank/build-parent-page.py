# -*- coding: utf-8 -*-
"""生成家长会用的「课程概述」网页（单文件 HTML，离线可开、可打印）。"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "家长会" / "Python课程概述-家长版.html"

_spec = importlib.util.spec_from_file_location(
    "bank", str(ROOT / "tools" / "luogu-bank" / "build-bank-plan.py"))
bank = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bank)

TITLES = bank.load_titles()
ROWS = bank.ROWS
BY_PID = {r[1]: r for r in ROWS}
CHAPTER_OF = {r[1]: r[0] for r in ROWS}

GRADE_NUM = {"三上": 1, "三下": 2, "四上": 3, "四下": 4}

# 13 个教学单元，共 26 次课（每周 1 次，每次 90 分钟）
UNITS = [
    dict(no=1, stage=1, name="让程序开口说话", sessions=2, grade=1,
         syntax="print、变量、input + int",
         math="无（只用到三年级上「加法」）",
         goal="能在屏幕上输出一句话、读入两个数并算出来",
         pids="B2002 B2003 B2005 B2025 B2007 B2008 B2009 B2010"),
    dict(no=2, stage=1, name="把中文题翻成算式", sessions=2, grade=1,
         syntax="四则运算、// 与 %、格式化输出",
         math="3上 四则运算与数位；3下 有余数除法",
         goal="看到「元角分、时分秒、进一法」能自己列式",
         pids="B2028 B2032 B2004 B2614 B3793 P1421 P1425"),
    dict(no=3, stage=1, name="第一次做选择", sessions=2, grade=2,
         syntax="if / elif / else、and / or、比较运算",
         math="3上 比大小；3下 倍数与余数",
         goal="把「如果……就……否则……」写成三种分支",
         pids="B2037 B2039 B2040 B2041 B2042 B2044 B2049"),
    dict(no=4, stage=1, name="条件一多也不慌", sessions=2, grade=4,
         syntax="复合条件、多路分支、分段计价",
         math="4上 分段计算；4下 三角形三边关系",
         goal="先把所有情况列成清单，再一段一段写",
         pids="B2048 B2050 B2052 B2150 B3835 B3847 P1051"),
    dict(no=5, stage=2, name="循环：让电脑重复干活", sessions=2, grade=1,
         syntax="for、range、累加器、计数器、打擂台",
         math="3上 加减法；3下 奇数",
         goal="会写「重复 n 次」「一直做到某条件」",
         pids="B2057 B2058 B2059 B2061 B2067 B2077 B2083"),
    dict(no=6, stage=2, name="循环里的老套路", sessions=2, grade=2,
         syntax="while、嵌套循环、边读边算",
         math="3下 有余数除法；3上 加法",
         goal="看见「累加、数个数、找最大」就想到对应模板",
         pids="B2157 B2607 B3839 B4001 P1085 P1150"),
    dict(no=7, stage=2, name="循环实战", sessions=2, grade=3,
         syntax="周期判断、方案比较、双层循环",
         math="4上 单价×数量；3上 星期",
         goal="独立读完一道 300 字以上的题并写出循环",
         pids="P1424 P1534 P1909 P2669"),
    dict(no=8, stage=2, name="拆数字：把数位拿在手里", sessions=2, grade=1,
         syntax="n % 10、n // 10、逐位统计、暴力枚举",
         math="3上 数位；3下 小数",
         goal="能把任意整数一位一位拆开再拼回去",
         pids="B2152 B2154 B2073 B2068 B2071 P1980 P1554 B4553 B3659"),
    dict(no=9, stage=3, name="列表：先把数据存起来", sessions=2, grade=3,
         syntax="列表、下标、len、遍历、计数数组",
         math="3上 计数；4上 区间与数轴",
         goal="知道什么时候该「先存再算」",
         pids="B2087 B2089 B2093 B2096 B2097 B2098 B3867 P1046 P1047"),
    dict(no=10, stage=3, name="列表进阶：去重与排序", sessions=2, grade=1,
         syntax="sort、去重标记、多重循环比较",
         math="3上 比大小；3下 序数与年月日",
         goal="会排序、去重、找第 k 个",
         pids="P1059 P1104 P1116 P1138 P1177 P1427 P1428 P2550 B4555"),
    dict(no=11, stage=3, name="字符串：把文字当格子", sessions=2, grade=1,
         syntax="遍历字符、ord / chr、切片、split",
         math="3上 数位与计数",
         goal="能统计字符、判断回文、按空格切词",
         pids="B2017 B2018 B2109 B2110 B2115 B2119 B2120 B2123"),
    dict(no=12, stage=3, name="字符串实战", sessions=2, grade=3,
         syntax="字符位移、加权求和、画柱状图",
         math="4上 乘法与取余；3下 时分秒",
         goal="能把一条长规则（ISBN、凯撒密码）完整实现",
         pids="B2124 B2155 P1042 P1055 P1615 P1914 P1598"),
    dict(no=13, stage=3, name="函数与递归：学会偷懒", sessions=2, grade=4,
         syntax="def、return、参数、递归",
         math="4上 连乘；4下 平均数",
         goal="会把重复代码抽成函数，能写 3 行以内的递归",
         pids="B2145 P5737 P5739 P5743 P5738 B2064"),
]

STAGES = {
    1: dict(name="阶段一 · 打地基", span="第 1–8 次课",
            desc="从「输出一句话」到「用分支做判断」。这个阶段的目标不是做题多，而是让孩子习惯「读题 → 拆步骤 → 写代码」的节奏。"),
    2: dict(name="阶段二 · 学会工具", span="第 9–16 次课",
            desc="循环是编程的分水岭。这个阶段会反复练四件套：累加、计数、找最大、枚举，直到孩子看到题目就知道用哪个。"),
    3: dict(name="阶段三 · 独立解题", span="第 17–26 次课",
            desc="列表、字符串、函数三样工具到手，开始做完整的小项目式题目，为转 C++ 做准备。"),
}

TOTAL_SESSIONS = sum(u["sessions"] for u in UNITS)
TOTAL_PROBLEMS = sum(len(u["pids"].split()) for u in UNITS)

# ---------- 生成单元卡片 ----------
def unit_cards():
    out = []
    cur_stage = None
    for u in UNITS:
        if u["stage"] != cur_stage:
            cur_stage = u["stage"]
            st = STAGES[cur_stage]
            out.append('<div class="stage-sep"><b>%s</b><span>%s</span></div>'
                       % (esc(st["name"]), esc(st["span"])))
        pids = u["pids"].split()
        rows = []
        for p in pids:
            r = BY_PID[p]
            rows.append(
                "<tr><td class='pid'>%s</td><td>%s</td><td class='diff'>%s</td>"
                "<td>%s</td><td>%s</td></tr>" % (
                    p, esc(TITLES[p]), r[2], esc(r[3]), esc(r[4])))
        out.append("""
    <article class="unit" data-unit="{no}" data-grade="{grade}">
      <div class="unit-head">
        <div class="unit-no">第 {no} 单元</div>
        <h3>{name}</h3>
        <div class="unit-meta"><span class="chip">{sessions} 次课</span><span class="chip">{n} 道题</span><span class="chip date-chip" data-range="{no}">日期待填</span></div>
      </div>
      <div class="unit-body">
        <p class="goal">{goal}</p>
        <dl>
          <dt>新语法</dt><dd>{syntax}</dd>
          <dt>对应数学</dt><dd>{math}</dd>
        </dl>
        <details>
          <summary>这一单元的 {n} 道题（点开看）</summary>
          <table class="plist">
            <thead><tr><th>题号</th><th>题目</th><th>难度</th><th>考点</th><th>数学点</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </details>
      </div>
    </article>""".format(no=u["no"], grade=u["grade"], name=esc(u["name"]),
                         sessions=u["sessions"], n=len(pids), goal=esc(u["goal"]),
                         syntax=esc(u["syntax"]), math=esc(u["math"]),
                         rows="".join(rows)))
    return "".join(out)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def chapter_table():
    out = []
    for ci, ch in enumerate(bank.CHAPTERS):
        rows = [r for r in ROWS if r[0] == ci]
        units = [str(u["no"]) for u in UNITS if any(CHAPTER_OF[p] == ci for p in u["pids"].split())]
        out.append("<tr><td><b>%s</b></td><td class='num'>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            esc(ch["name"]), len(rows), esc(ch["keys"]),
            "、".join("U" + x.zfill(2) for x in units),
            esc(ch["goal"].split("；")[0])))
    return "".join(out)


def stage_block():
    out = []
    for sid in (1, 2, 3):
        st = STAGES[sid]
        n_sess = sum(u["sessions"] for u in UNITS if u["stage"] == sid)
        n_prob = sum(len(u["pids"].split()) for u in UNITS if u["stage"] == sid)
        out.append("""
      <div class="stage">
        <div class="stage-label">%s</div>
        <div class="stage-span">%s · %d 道题</div>
        <p>%s</p>
      </div>""" % (esc(st["name"]), esc(st["span"]), n_prob, esc(st["desc"])))
    return "".join(out)


UNITS_JSON = json.dumps([dict(no=u["no"], name=u["name"], sessions=u["sessions"], grade=u["grade"], pids=u["pids"]) for u in UNITS],
                        ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>小学 Python 编程课 · 家长说明</title>
<style>
  :root{
    --ink:#16202e; --ink2:#4a5a6e; --line:#e3e8ef; --bg:#f6f8fb;
    --blue:#1f4e79; --blue2:#2f6feb; --orange:#e8873a; --green:#2c8a5f;
    --card:#ffffff; --shadow:0 1px 2px rgba(16,32,58,.06),0 8px 24px rgba(16,32,58,.06);
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{margin:0;background:var(--bg);color:var(--ink);
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,-apple-system,sans-serif;
    line-height:1.65;font-size:15px}
  .wrap{max-width:1060px;margin:0 auto;padding:0 20px}

  /* hero */
  .hero{background:linear-gradient(135deg,#122c47 0%,#1b4a72 55%,#22597f 100%);color:#fff;padding:48px 0 40px}
  .hero .kicker{letter-spacing:.16em;font-size:12px;opacity:.72;text-transform:uppercase}
  .hero h1{margin:10px 0 8px;font-size:32px;line-height:1.3;font-weight:700}
  .hero h1 em{font-style:normal;color:#ffd08a}
  .hero p{margin:0;max-width:640px;color:#cfe0f0;font-size:15px}
  .hero .nums{display:flex;gap:14px;flex-wrap:wrap;margin-top:26px}
  .hero .num{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.16);
    border-radius:12px;padding:12px 18px;min-width:118px}
  .hero .num b{display:block;font-size:24px;line-height:1.2}
  .hero .num span{font-size:12px;color:#bcd3e8}

  /* 学员信息 */
  .panel{background:var(--card);border-radius:16px;box-shadow:var(--shadow);padding:22px 24px;margin:-24px 0 0;position:relative}
  .panel h2{margin:0 0 4px;font-size:17px}
  .panel .hint{margin:0 0 14px;color:var(--ink2);font-size:13px}
  .form{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
  .field{display:flex;flex-direction:column;gap:6px}
  .field label{font-size:12px;color:var(--ink2)}
  .field input,.field select{appearance:none;border:1px solid var(--line);background:#fff;border-radius:9px;
    padding:9px 11px;font-size:14px;color:var(--ink);font-family:inherit;width:100%}
  .field input:focus,.field select:focus{outline:2px solid #bcd0f0;border-color:var(--blue2)}
  .summary{margin:16px 0 0;padding:14px 16px;border-radius:11px;background:#f1f6fd;border-left:4px solid var(--blue2);font-size:14px}
  .summary b{color:var(--blue)}

  /* sections */
  section{margin:34px 0}
  .sec-title{display:flex;align-items:baseline;gap:10px;margin:0 0 14px}
  .sec-title h2{margin:0;font-size:20px}
  .sec-title span{color:var(--ink2);font-size:13px}
  .lead{color:var(--ink2);margin:-6px 0 16px;max-width:760px}

  .stages{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
  .stage{background:var(--card);border-radius:13px;box-shadow:var(--shadow);padding:18px;border-top:3px solid var(--blue2)}
  .stage:nth-child(2){border-top-color:var(--orange)}
  .stage:nth-child(3){border-top-color:var(--green)}
  .stage-label{font-weight:700;font-size:15px}
  .stage-span{color:var(--blue2);font-size:12px;margin:2px 0 8px;letter-spacing:.02em}
  .stage p{margin:0;color:var(--ink2);font-size:13.5px}

  /* units */
  .timeline{position:relative;padding-left:26px}
  .timeline:before{content:"";position:absolute;left:7px;top:8px;bottom:8px;width:2px;background:linear-gradient(#c9d8ea,#e6eef7)}
  .stage-sep{display:flex;align-items:baseline;gap:10px;margin:16px 0 10px;padding-left:2px}
  .stage-sep b{font-size:13px;color:var(--blue);letter-spacing:.02em}
  .stage-sep span{font-size:12px;color:var(--ink2)}
  .unit.ahead{box-shadow:0 0 0 1px #f3dcc2, var(--shadow)}
  .unit{position:relative;background:var(--card);border-radius:13px;box-shadow:var(--shadow);margin:0 0 14px;overflow:hidden}
  .unit:before{content:"";position:absolute;left:-24px;top:22px;width:10px;height:10px;border-radius:50%;
    background:#fff;border:2px solid var(--blue2)}
  .unit-head{padding:16px 18px 12px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;align-items:baseline;gap:8px}
  .unit-no{font-size:12px;color:var(--orange);font-weight:700;letter-spacing:.04em}
  .unit-head h3{margin:0;font-size:16px;flex:1 1 200px}
  .unit-meta{display:flex;gap:6px;flex-wrap:wrap}
  .chip{font-size:11.5px;background:#eef3f9;color:#33506e;border-radius:999px;padding:3px 9px}
  .date-chip{background:#fff4e8;color:#9a5b18}
  .unit-body{padding:14px 18px 16px}
  .goal{margin:0 0 10px;font-weight:600;font-size:14px}
  .unit dl{display:grid;grid-template-columns:78px 1fr;gap:6px 10px;margin:0 0 10px}
  .unit dt{color:var(--ink2);font-size:12.5px;padding-top:1px}
  .unit dd{margin:0;font-size:13.5px}
  details{border-top:1px dashed var(--line);padding-top:9px}
  details summary{cursor:pointer;font-size:13px;color:var(--blue2)}
  details[open] summary{margin-bottom:8px}
  table{width:100%;border-collapse:collapse;font-size:12.8px}
  .plist th,.plist td{text-align:left;padding:6px 8px;border-bottom:1px solid #eef1f6}
  .plist th{color:var(--ink2);font-weight:500;background:#fafbfd}
  .pid{font-family:ui-monospace,Consolas,monospace;color:var(--blue);white-space:nowrap}
  .diff{white-space:nowrap;color:var(--ink2)}

  /* chapter table */
  .tbl-card{background:var(--card);border-radius:13px;box-shadow:var(--shadow);padding:6px 4px;overflow-x:auto}
  .chap th,.chap td{padding:10px 14px;border-bottom:1px solid var(--line);text-align:left;font-size:13.5px}
  .chap th{color:var(--ink2);font-weight:600;background:#fafbfd;font-size:12.5px}
  .chap td.num{font-variant-numeric:tabular-nums;font-weight:700;color:var(--blue)}
  .chap tr:last-child td{border-bottom:0}

  /* 对照表 */
  .compare{display:grid;grid-template-columns:1fr 1fr;gap:0;background:var(--card);border-radius:13px;overflow:hidden;box-shadow:var(--shadow)}
  .compare>div{padding:16px 18px}
  .compare>div:first-child{border-right:1px solid var(--line);background:#fbfcfd}
  .compare h4{margin:0 0 8px;font-size:13px;color:var(--ink2);font-weight:600}
  .compare ul{margin:0;padding-left:18px;font-size:13.5px}
  .compare li{margin:4px 0}

  .cards3{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
  .card{background:var(--card);border-radius:13px;box-shadow:var(--shadow);padding:18px}
  .card h4{margin:0 0 8px;font-size:14px}
  .card p,.card li{color:var(--ink2);font-size:13.5px}
  .card ul{margin:0;padding-left:18px}
  .card li{margin:3px 0}

  .why{background:linear-gradient(135deg,#fdf6ee,#fdfbf7);border:1px solid #f3e3cf;border-radius:13px;padding:20px 22px}
  .why h3{margin:0 0 8px;font-size:16px}
  .why p{margin:0 0 8px;color:#6b5335;font-size:13.8px}

  .months{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
  .month{background:var(--card);border-radius:13px;box-shadow:var(--shadow);padding:16px 18px;border-top:3px solid #cfe0f3}
  .month.now{border-top-color:var(--orange)}
  .month h4{margin:0 0 2px;font-size:15px}
  .month .sub{font-size:11.5px;color:var(--ink2);margin-bottom:8px}
  .month ul{margin:0;padding-left:0;list-style:none}
  .month li{font-size:13px;padding:5px 0;border-bottom:1px dashed #eef1f6;display:flex;gap:8px}
  .month li:last-child{border-bottom:0}
  .month li b{color:var(--blue);font-weight:600;white-space:nowrap}
  .month li span{color:var(--ink2)}
  footer{margin:40px 0 30px;color:#8795a8;font-size:12px;text-align:center}
  .toolbar{position:fixed;right:18px;bottom:18px;display:flex;gap:8px}
  .toolbar button{border:0;border-radius:999px;padding:11px 18px;background:var(--blue);color:#fff;font-size:13px;
    cursor:pointer;box-shadow:0 6px 18px rgba(31,78,121,.3);font-family:inherit}
  .toolbar button.ghost{background:#fff;color:var(--blue);box-shadow:var(--shadow)}

  @media (max-width:640px){
    .hero h1{font-size:24px}
    .compare{grid-template-columns:1fr}
    .compare>div:first-child{border-right:0;border-bottom:1px solid var(--line)}
    .unit{--x:0}
  }
  @media print{
    body{background:#fff}
    .toolbar,.hero .nums{display:none}
    .hero{background:#fff;color:#000;padding:0 0 12px;border-bottom:2px solid #1f4e79}
    .hero p{color:#333}
    .hero h1 em{color:#000}
    .panel{box-shadow:none;margin:12px 0 0;padding:0}
    .panel .form{display:none}
    .unit,.stage,.card,.tbl-card,.compare,.why{box-shadow:none;border:1px solid #ccc;break-inside:avoid}
    details{display:block}
    details>summary{display:none}
    details:not([open])>*{display:block}
    section{break-inside:avoid}
  }
</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <div class="kicker">家长说明会 · 课程概述</div>
    <h1>小学 Python 编程课 · <em>半年进阶计划</em></h1>
    <p>面向三上到四下的孩子，用 26 次课、94 道题，把 Python 的基础语法走一遍，并顺手把三四年级的数学用起来 —— 每周一次课，半年左右走完，算上假期大约七个月，之后具备转入 C++ 的基础。</p>
    <div class="nums">
      <div class="num"><b>7</b><span>个章节</span></div>
      <div class="num"><b>94</b><span>道配套题</span></div>
      <div class="num"><b>26</b><span>次课（90 分钟）</span></div>
      <div class="num"><b>≈6</b><span>个月（含假期 7 个月）</span></div>
    </div>
  </div>
</header>

<div class="wrap">

  <div class="panel">
    <h2>先填一下孩子的信息</h2>
    <p class="hint">填完下面的时间表会自动算出来；打印时会隐藏这一栏，只留结论。</p>
    <div class="form">
      <div class="field"><label>孩子姓名</label><input id="name" placeholder="例如：小明" autocomplete="off"></div>
      <div class="field"><label>当前年级</label>
        <select id="grade">
          <option value="三上">三年级上学期</option>
          <option value="三下" selected>三年级下学期</option>
          <option value="四上">四年级上学期</option>
          <option value="四下">四年级下学期</option>
        </select>
      </div>
      <div class="field"><label>第一次上课日期</label><input id="start" type="date"></div>
      <div class="field"><label>上课频率</label>
        <select id="freq">
          <option value="1" selected>每周 1 次</option>
          <option value="2">每周 2 次</option>
        </select>
      </div>
    </div>
    <p class="summary" id="summary"></p>
  </div>

  <section>
    <div class="sec-title"><h2>一、整个课程分三个阶段</h2><span>先会用，再会想，最后能独立做</span></div>
    <div class="stages">__STAGES__</div>
  </section>

  <section>
    <div class="sec-title"><h2>二、13 个单元，26 次课</h2><span>每个单元 2 次课，讲一个语法点 + 一组题</span></div>
    <p class="lead">每个单元都是「先讲 20 分钟语法 → 一起做 1 道例题 → 孩子独立做 2–3 道 → 当堂讲评」。题号可以直接在洛谷搜到，家长也能点开看题目。</p>
    <div class="timeline">__UNITS__</div>
  </section>

  <section>
    <div class="sec-title"><h2>三、按月看进度</h2><span>每个月学什么，一目了然</span></div>
    <p class="lead">下面是按你填的日期自动排出来的月度计划。每个月讲完 1–2 个单元，月底做一次 20 分钟小测（不评分，只看能不能讲清楚）。</p>
    <div id="months" class="months"></div>
  </section>

  <section>
    <div class="sec-title"><h2>四、七个章节与数学知识点对照</h2><span>孩子学的每一个语法，都对应课本上的一个数学点</span></div>
    <div class="tbl-card">
      <table class="chap">
        <thead><tr><th>章节</th><th>题数</th><th>核心语法</th><th>对应单元</th><th>孩子学完能做到</th></tr></thead>
        <tbody>__CHAP__</tbody>
      </table>
    </div>
  </section>

  <section>
    <div class="sec-title"><h2>五、半年后，孩子会变成什么样</h2><span>左边是现在，右边是结课</span></div>
    <div class="compare">
      <div>
        <h4>现在（入学时）</h4>
        <ul>
          <li>会用电脑，但没写过代码</li>
          <li>看到数学应用题会算，但说不清步骤</li>
          <li>遇到长题目容易慌</li>
          <li>不知道「程序」和「算式」的区别</li>
        </ul>
      </div>
      <div>
        <h4>结课时</h4>
        <ul>
          <li>能独立写出 20–40 行的完整程序</li>
          <li>拿到题目先列步骤，再写代码</li>
          <li>会用循环处理「重复」，用列表存「一批数据」</li>
          <li>能自己调试报错：看懂报错行号，找到写错的那一行</li>
          <li>具备直接进入 C++ 语法学习的底子</li>
        </ul>
      </div>
    </div>
  </section>

  <section>
    <div class="sec-title"><h2>六、每次课怎么上、作业多少</h2><span>家长最关心的时间投入</span></div>
    <div class="cards3">
      <div class="card">
        <h4>90 分钟课堂</h4>
        <ul>
          <li>20 分钟：讲新语法（板书 + 现场演示）</li>
          <li>15 分钟：一起做 1 道例题</li>
          <li>40 分钟：孩子独立做 2–3 道，老师巡场</li>
          <li>15 分钟：讲评 + 记录错题</li>
        </ul>
      </div>
      <div class="card">
        <h4>课后作业</h4>
        <ul>
          <li>每次课 2 道题，约 30–40 分钟</li>
          <li>不要求全对，要求写出「卡在哪一步」</li>
          <li>下次课开头 10 分钟对答案</li>
        </ul>
      </div>
      <div class="card">
        <h4>怎么判断学懂了</h4>
        <ul>
          <li>每章最后 1–2 道「过关题」必须独立完成</li>
          <li>能用自己的话讲清「这段代码在干什么」</li>
          <li>换个数字、换个问法还能写出来</li>
        </ul>
      </div>
    </div>
  </section>

  <section>
    <div class="why">
      <h3>为什么半年到七个月后转 C++？</h3>
      <p>Python 语法接近口语，适合建立「程序思维」；但它把很多细节藏起来了（类型、内存、边界）。等孩子能独立写出「循环 + 列表 + 函数」的程序，说明思维已经立住，这时候转 C++，学的其实是「怎么把想法精确地写给机器看」，而不是从零再学一遍编程。</p>
      <p>这 94 道题覆盖了 C++ 入门需要的全部前置概念：输入输出、分支、循环、数组、字符串、函数、递归。所以结课时不需要「补 Python」，可以直接进 C++。</p>
    </div>
  </section>

  <footer>题号均可在洛谷（luogu.com.cn/problem/题号）查到原题 · 本页可直接打印或另存为 PDF 发给家长</footer>
</div>

<div class="toolbar">
  <button class="ghost" onclick="window.print()">打印 / 存 PDF</button>
</div>

<script>
const UNITS = __UNITS_JSON__;
const NAMES = {1:"一",2:"二",3:"三",4:"四",5:"五",6:"六",7:"七",8:"八",9:"九",10:"十",11:"十一",12:"十二",13:"十三"};
const GRADE_LABEL = {"三上":"三年级上学期","三下":"三年级下学期","四上":"四年级上学期","四下":"四年级下学期"};
const GRADE_NUM = {"三上":1,"三下":2,"四上":3,"四下":4};

function fmt(d){
  return d.getFullYear() + "年" + (d.getMonth()+1) + "月" + d.getDate() + "日";
}
function addDays(d, n){ const x = new Date(d.getTime()); x.setDate(x.getDate()+n); return x; }

function update(){
  const name = (document.getElementById("name").value || "").trim();
  const grade = document.getElementById("grade").value;
  const startVal = document.getElementById("start").value;
  const freq = parseInt(document.getElementById("freq").value, 10);

  const summary = document.getElementById("summary");
  const chips = document.querySelectorAll("[data-range]");

  if(!startVal){
    summary.innerHTML = "填写「第一次上课日期」后，这里会自动算出每个单元的起止时间。";
    chips.forEach(c => c.textContent = "日期待填");
    return;
  }
  const start = new Date(startVal + "T00:00:00");
  const step = 7 / freq;      // 每次课间隔多少天
  let cursor = 0;             // 已经排了多少次课
  let endAll = start;

  UNITS.forEach(u => {
    const s = addDays(start, Math.round(cursor * step));
    const e = addDays(start, Math.round((cursor + u.sessions - 1) * step));
    cursor += u.sessions;
    endAll = e;
    const chip = document.querySelector('[data-range="' + u.no + '"]');
    if(chip){
      chip.textContent = fmt(s) + " – " + fmt(e);
      chip.title = "本单元用到 " + (u.grade >= 4 ? "四年级下" : u.grade === 3 ? "四年级上" : u.grade === 2 ? "三年级下" : "三年级上") + " 的数学";
    }
    const card = document.querySelector('[data-unit="' + u.no + '"]');
    if(card){
      const ahead = u.grade > GRADE_NUM[grade];
      card.style.opacity = ahead ? ".82" : "1";
      card.classList.toggle("ahead", ahead);
    }
  });

  renderMonths(start, step);

  const total = UNITS.reduce((a,u)=>a+u.sessions,0);
  const weeks = Math.round((endAll - start) / (1000*60*60*24*7));
  const who = name ? name + " 同学" : "孩子";
  const ahead = UNITS.filter(u => u.grade > GRADE_NUM[grade]).length;
  summary.innerHTML = "<b>" + who + "</b>（" + GRADE_LABEL[grade] + "）从 <b>" + fmt(start) +
    "</b> 开始，每周 " + freq + " 次，共 " + total + " 次课，预计 <b>" + fmt(endAll) +
    "</b> 结课，跨度约 " + weeks + " 周。" +
    (ahead ? " 有 " + ahead + " 个单元会用到暂时还没学的数学，老师会在课上先补 10–20 分钟数学。" : " 所选年级的数学进度完全跟得上。");
}

function renderMonths(start, step){
  const box = document.getElementById("months");
  const groups = [];
  let cursor = 0;
  UNITS.forEach(u => {
    const s = addDays(start, Math.round(cursor * step));
    cursor += u.sessions;
    const key = s.getFullYear() + "-" + String(s.getMonth()+1).padStart(2,"0");
    let g = groups.find(x => x.key === key);
    if(!g){ g = {key:key, y:s.getFullYear(), m:s.getMonth()+1, items:[]}; groups.push(g); }
    g.items.push(u);
  });
  box.innerHTML = groups.map((g, i) => {
    const sessions = g.items.reduce((a,u)=>a+u.sessions,0);
    const probs = g.items.reduce((a,u)=>a+u.pids.split(" ").length,0);
    const isLast = i === groups.length-1;
    return '<div class="month' + (isLast ? ' now' : '') + '">' +
      '<h4>' + g.y + ' 年 ' + g.m + ' 月' + (isLast ? ' · 结课' : '') + '</h4>' +
      '<div class="sub">' + sessions + ' 次课 · ' + probs + ' 道题</div>' +
      '<ul>' + g.items.map(u => '<li><b>第' + NAMES[u.no] + '单元</b><span>' + u.name +
        '（' + u.sessions + ' 次课）</span></li>').join('') + '</ul></div>';
  }).join("");
}

document.getElementById("name").addEventListener("input", update);
document.getElementById("grade").addEventListener("change", update);
document.getElementById("start").addEventListener("change", update);
document.getElementById("freq").addEventListener("change", update);

// 默认：下一个周六
(function initDate(){
  const d = new Date();
  const delta = (6 - d.getDay() + 7) % 7 || 7;
  d.setDate(d.getDate() + delta);
  const iso = d.getFullYear() + "-" + String(d.getMonth()+1).padStart(2,"0") + "-" + String(d.getDate()).padStart(2,"0");
  document.getElementById("start").value = iso;
  update();
})();
</script>
</body>
</html>
"""


def main():
    html = HTML.replace("__STAGES__", stage_block())
    html = html.replace("__UNITS__", unit_cards())
    html = html.replace("__CHAP__", chapter_table())
    html = html.replace("__UNITS_JSON__", UNITS_JSON)
    assert "__" not in html.split("__UNITS_JSON__")[0][-200:]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print("OK", OUT)
    print("units", len(UNITS), "sessions", TOTAL_SESSIONS, "problems", TOTAL_PROBLEMS)
    for u in UNITS:
        for p in u["pids"].split():
            assert p in BY_PID, p
    assert TOTAL_PROBLEMS == len(ROWS), (TOTAL_PROBLEMS, len(ROWS))


if __name__ == "__main__":
    main()
