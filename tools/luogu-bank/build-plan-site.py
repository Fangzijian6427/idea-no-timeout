# -*- coding: utf-8 -*-
"""生成「学生学习规划报告」：阶段级内容 + 两栏版式。

思路：沿用旧模板的 <head> 样式（视觉不变），重写 <body> 结构；
课程内容拆到 data/*.js，Python 的五个阶段在这里按「学什么 / 数学」重新撰写。

用法：python tools/luogu-bank/build-plan-site.py
输出：output/学习规划报告/{index.html, index.standalone.html} + data/*.js
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD_HTML = ROOT / "tools" / "luogu-bank" / "_old_index.html"
OLD_DATA = ROOT / "tools" / "luogu-bank" / "_old_data.json"
SITE = ROOT / "tools" / "luogu-bank" / "site"
OUT = ROOT / "output" / "学习规划报告"
DATA = OUT / "data"

OLD = json.loads(OLD_DATA.read_text(encoding="utf-8"))

# ---------------------------------------------------------------- Python 五阶段
PY_STAGES = [
    {
        "id": "P1", "name": "顺序结构", "sessions": 4,
        "lead": "让孩子第一次用代码指挥电脑，把「读进来、算一算、说出去」这条线跑通。",
        "points": [
            {"title": "程序的三步：读入 → 计算 → 输出", "desc": "先看整体，再拆每一行"},
            {"title": "变量：给数据起个名字", "desc": "盒子里的东西可以换，名字不变"},
            {"title": "整除与取余", "desc": "// 和 % 不是数学里的除法，是「分完剩下多少」"},
            {"title": "输入进来的是文字", "desc": "要转成数字才能算，这是第一个真坑"},
            {"title": "把一道应用题翻译成几行代码", "desc": "先写中文步骤，再逐句翻译"},
            {"title": "看懂报错信息", "desc": "错在第几行、错在哪个词，不靠猜"},
            {"title": "输出格式：空格、换行、保留几位小数", "desc": "算对了也要说清楚"},
        ],
        "math": [
            {"title": "万以内加减法", "grade": "3上"},
            {"title": "乘除法竖式", "grade": "3上"},
            {"title": "带余除法", "grade": "3下"},
            {"title": "单位换算", "grade": "3下"},
            {"title": "大数的认识", "grade": "4上"},
        ],
        "tips": [
            "这个阶段不追求难，只追求「我能让电脑听话」的成就感。",
            "第一次让孩子看自己手算和程序算的差距，比讲十遍都有用。",
        ],
    },
    {
        "id": "P2", "name": "选择结构", "sessions": 4,
        "lead": "让程序学会「看情况办事」，把生活里的判断翻译成条件。",
        "points": [
            {"title": "条件表达式与真假", "desc": "比较的结果不是数字，是「成立 / 不成立」"},
            {"title": "if / else：两条路选一条"},
            {"title": "elif：情况多于两种"},
            {"title": "and / or / not 的组合", "desc": "把几个条件连成一个判断"},
            {"title": "区间与边界", "desc": "该用 > 还是 >=，差一个等号就是错"},
            {"title": "先把规则列成表，再写代码", "desc": "情况没列全，代码一定漏"},
            {"title": "空分支也是分支", "desc": "什么都不做，也要写出来"},
        ],
        "math": [
            {"title": "数的大小比较", "grade": "3上"},
            {"title": "奇偶判断", "grade": "3下"},
            {"title": "估算与近似", "grade": "3下"},
            {"title": "运算定律与简算", "grade": "4下"},
        ],
        "tips": [
            "让孩子先用中文把「所有情况」说全，再动键盘。",
            "故意漏掉一个 else，让他自己发现 bug，比讲语法印象深。",
        ],
    },
    {
        "id": "P3", "name": "循环结构", "sessions": 8,
        "lead": "让电脑替孩子重复干活——从「做 100 次」到「一直做到满足条件」。",
        "points": [
            {"title": "for 与 range：重复固定次数"},
            {"title": "while 与终止条件", "desc": "写错就是死循环，这是必经的一课"},
            {"title": "累加器与计数器", "desc": "一个变量专门负责「攒」"},
            {"title": "打擂台求最大最小", "desc": "先让第一个上场，后面一个个比"},
            {"title": "嵌套循环与图形输出", "desc": "外层管行，内层管列"},
            {"title": "拆数位：取余拿末位、整除丢掉", "desc": "12345 怎么一位一位拿出来"},
            {"title": "枚举：把所有可能试一遍", "desc": "想不全就先全试，这是最朴素的办法"},
        ],
        "math": [
            {"title": "乘法与倍数", "grade": "3上"},
            {"title": "周期规律", "grade": "3下"},
            {"title": "条形统计图", "grade": "4上"},
            {"title": "平均数", "grade": "4下"},
            {"title": "运算定律", "grade": "4下"},
        ],
        "tips": [
            "「1 加到 100」的故事最好用，孩子会记住一辈子。",
            "讲 while 时反复问一句：它什么时候停？",
        ],
    },
    {
        "id": "P4", "name": "列表", "sessions": 6,
        "lead": "数据从「一个数」变成「一串数」，学会存、取、遍历、找。",
        "points": [
            {"title": "列表就是一排格子", "desc": "下标从 0 开始，这个反直觉要讲透"},
            {"title": "往里加、数个数", "desc": "append 和 len 是最常用的两个动作"},
            {"title": "遍历与累加", "desc": "把一串数挨个看一遍"},
            {"title": "查找与统计", "desc": "出现过几次、有没有出现过"},
            {"title": "去重：只留第一次出现的"},
            {"title": "排序与最值", "desc": "先排好，很多问题就简单了"},
            {"title": "一维数据的常见套路", "desc": "读入 → 处理 → 输出，三步走"},
        ],
        "math": [
            {"title": "统计表与条形图", "grade": "4上"},
            {"title": "平均数", "grade": "4下"},
            {"title": "比较与排序", "grade": "3上"},
            {"title": "集合与去重", "grade": "4下"},
        ],
        "tips": [
            "用一张成绩单举例：存进去、算平均、找最高。",
            "「下标从 0 开始」一定要现场演示一次，孩子会愣住。",
        ],
    },
    {
        "id": "P5", "name": "字符串与函数", "sessions": 4,
        "lead": "文字也是数据，函数是把重复的方法打包——这也是通向 C++ 的最后一块。",
        "points": [
            {"title": "字符串是一串字符", "desc": "也能数、也能一个一个拿"},
            {"title": "遍历字符与计数", "desc": "统计某个字出现了几次"},
            {"title": "字符与编码", "desc": "ord / chr：字母背后是数字"},
            {"title": "切片与反转", "desc": "取一段、倒过来"},
            {"title": "自定义函数：参数与返回值", "desc": "把一段逻辑打包，起个名字"},
            {"title": "把重复的代码收进函数"},
            {"title": "递归初体验", "desc": "阶乘、汉诺塔：只要求看懂"},
        ],
        "math": [
            {"title": "位值制", "grade": "4上"},
            {"title": "数字编码", "grade": "4上"},
            {"title": "找规律", "grade": "3下"},
            {"title": "鸡兔同笼（列表法）", "grade": "4下"},
        ],
        "tips": [
            "函数就是图形化里的「自制积木」，孩子一听就懂。",
            "递归只要求看懂，不要求独立写——这句话要跟家长说清楚。",
        ],
    },
]

# ---------------------------------------------------------------- 课时与家长提示
# 课时：拿到机构的真实排课后填这里（键是阶段 id，值是「次课」数）。
# 留空时页面只按「阶段」展示，不会凭空写出课时数字。
SESSIONS = {
    "图形化编程": {},
    "C++": {},
}

# 给家长的话：每个阶段两条，讲的是「这一阶段怎么陪」，不是知识点复述。
TIPS = {
    ("图形化编程", "S1"): [
        "这一阶段先让孩子「玩得起来」：能点绿旗、能让角色动，比积木摆得规范更重要。",
        "课后让孩子用普通话把「角色先做什么、再做什么」说一遍，就是在练顺序结构。",
    ],
    ("图形化编程", "S2"): [
        "变量是这一阶段的坎：用「得分」「生命值」这种孩子有感觉的名字，比讲定义管用。",
        "遇到坐标和方向，先让孩子在房间里走一遍，再回到屏幕上看 X、Y。",
    ],
    ("图形化编程", "S3"): [
        "列表不用急着讲下标：先让孩子做一个「记录得分」的作品，需要时再引入。",
        "孩子想做的作品常比课程要求复杂，允许他多做，那是兴趣在起作用。",
    ],
    ("图形化编程", "S4"): [
        "最后一阶段的评价标准是「能独立做完一个作品」，不是「作品多完美」。",
        "让孩子把作品讲给家人听一遍，讲得清楚，说明逻辑真的通了。",
    ],
    ("C++", "C1"): [
        "C++ 的第一道坎是编译错误：教孩子先读报错第一行、再找行号，不要从头到尾盯着代码看。",
        "输入输出格式（空格、换行）要一开始就讲究，后面所有题都靠它。",
    ],
    ("C++", "C2"): [
        "函数是这一阶段的核心：把重复代码收进函数，孩子会第一次觉得「程序可以变短」。",
        "递归只要求看懂，不要求独立写出来，别在这里卡住进度。",
    ],
    ("C++", "C3"): [
        "数组下标从 0 开始，画一遍格子图比讲十遍定义有用。",
        "二维数组先让孩子说清「行是第几次、列是什么」，再动手写循环。",
    ],
    ("C++", "C4"): [
        "这一阶段一道题写半小时是正常的，别用刷题量衡量进度。",
        "每题先让孩子说思路再说代码，思路比代码值钱。",
    ],
    ("C++", "竞赛"): [
        "竞赛段的目标是「敢上场」：先把会做的题稳稳做对，再谈难题。",
        "赛后复盘比多做一套题重要：错在哪、为什么错、下次怎么改。",
    ],
}


PAGE_HEAD = """<body>
    <div class="container">
        <div class="page-header">
            <div class="overline">Student Learning Plan</div>
            <h1>学生学习规划报告</h1>
            <div class="ornament"></div>
            <p class="subtitle">面向家长 · 这一阶段学什么 · 数学跟不跟得上</p>
        </div>

        <div class="form-card" id="formCard">
            <div class="form-header">
                <h2>学生学习规划</h2>
                <p>填好四项信息后点「确 定」生成报告，页面即刻锁定</p>
            </div>

            <div class="form-body">
                <div class="form-section">
                    <div class="section-header">
                        <div class="section-number">01</div>
                        <div class="section-title">学生档案</div>
                    </div>
                    <div class="form-row">
                        <div class="form-group">
                            <label class="form-label" for="studentName">学生姓名 <span class="required">*</span></label>
                            <input type="text" class="form-input" id="studentName" placeholder="请输入学生姓名">
                        </div>
                        <div class="form-group">
                            <label class="form-label" for="studentGrade">所在年级 <span class="required">*</span></label>
                            <input type="text" class="form-input" id="studentGrade" placeholder="如：三年级">
                        </div>
                        <div class="form-group">
                            <label class="form-label" for="studyCourse">学习课程 <span class="required">*</span></label>
                            <select class="form-select" id="studyCourse">
                                <option value="">请选择学习课程</option>
                                <option value="图形化编程">图形化编程</option>
                                <option value="Python">Python</option>
                                <option value="C++">C++</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label" for="currentStage">当前学习阶段 <span class="required">*</span></label>
                            <select class="form-select" id="currentStage">
                                <option value="">请先选择学习课程</option>
                            </select>
                        </div>
                    </div>
                </div>

                <div class="form-section">
                    <div class="section-header">
                        <div class="section-number">02</div>
                        <div class="section-title">学习概况</div>
                    </div>
                    <div id="overviewBox"></div>
                </div>

                <div class="form-section" id="prevStageSection">
                    <div class="section-header">
                        <div class="section-number">03</div>
                        <div class="section-title">已完成阶段 · 学到了什么</div>
                        <span class="section-hint" id="prevStageHint"></span>
                    </div>
                    <div id="prevStageContainer"></div>
                </div>

                <div class="form-section">
                    <div class="section-header">
                        <div class="section-number">04</div>
                        <div class="section-title">在读阶段 · 正在学什么</div>
                        <span class="section-hint" id="currStageHint"></span>
                    </div>
                    <div id="currStageContainer"></div>
                </div>

                <div class="form-section" id="nextStageSection">
                    <div class="section-header">
                        <div class="section-number">05</div>
                        <div class="section-title">下一阶段 · 接着学什么</div>
                        <span class="section-hint" id="nextStageHint"></span>
                    </div>
                    <div id="nextStageContainer"></div>
                </div>

                <div class="form-section">
                    <div class="section-header">
                        <div class="section-number">06</div>
                        <div class="section-title">学完这一段，孩子能做什么</div>
                    </div>
                    <div id="abilityBox"></div>
                </div>

                <div class="form-section" id="contestSection">
                    <div class="section-header section-header-noindex">
                        <div class="section-title">竞赛规划</div>
                        <span class="section-hint" id="contestHint"></span>
                    </div>
                    <div id="contestContainer"></div>
                </div>
            </div>

            <div class="button-group">
                <button class="btn btn-primary" id="lockBtn" onclick="lockForm()">确 定</button>
            </div>
        </div>
    </div>

"""


# 旧数据里的笔误 / 重复条目，生成时统一修正（不改动旧数据文件本身）
STAGE_TEXT_PATCH = {
    ("图形化编程", "S1"): {
        "replace": {"运行点击": "绿旗点击"},
        "drop": ["编程环境的基本操作"],
    },
    ("C++", "C2"): {
        "drop": ["程序控制结构综合应用"],
    },
}


def convert_legacy(stage_id, course):
    kb = OLD["KNOWLEDGE_BASE"][course][stage_id]
    patch = STAGE_TEXT_PATCH.get((course, stage_id), {})
    drop = set(patch.get("drop", []))
    replace = patch.get("replace", {})
    math = []
    for m in kb.get("math", []):
        if isinstance(m, dict):
            math.append({"title": m.get("title", ""), "desc": m.get("desc", "")})
        else:
            math.append({"title": m})
    points = []
    for t in kb.get("classroom", []):
        if t in drop:
            continue
        for old, new in replace.items():
            t = t.replace(old, new)
        points.append({"title": t})
    desc = OLD["STAGE_DESCRIPTIONS"][course][stage_id]
    return {
        "id": stage_id,
        "name": OLD["STAGE_NAMES"][course][stage_id],
        "desc": desc,
        "lead": desc,
        "sessions": SESSIONS.get(course, {}).get(stage_id, 0),
        "tips": TIPS.get((course, stage_id), []),
        "points": points,
        "math": math,
    }


# 赛事与阶段的对应关系。S1 是启蒙段，不安排赛事；S2 起可以参加创意编程/考级一类，
# S3–S4 才进入机器人、航天、信息素养等综合赛项。GESP 与 CSP 只认 Python/C++。
FIT_RULES = [
    ("GESP", ["P2", "P3", "P4", "P5", "C1", "C2"]),
    ("CSP-J/S", ["C3", "C4", "竞赛"]),
    ("信息素养", ["S3", "S4", "P4", "P5", "C1", "C2", "C3", "C4", "竞赛"]),
    ("人工智能", ["S3", "S4", "P4", "P5", "C1", "C2", "C3", "C4", "竞赛"]),
    ("机器人", ["S3", "S4", "P4", "P5", "C1", "C2"]),
    ("航天", ["S3", "S4", "P4", "P5", "C1", "C2"]),
    ("创客", ["S3", "S4", "P3", "P4", "P5", "C1", "C2"]),
    ("创意编程", ["S2", "S3", "S4", "P3", "P4", "P5", "C1", "C2"]),
    ("数字素养", ["S3", "S4", "P3", "P4", "P5", "C1", "C2"]),
    ("考级", ["S2", "S3", "S4", "P3", "P4", "P5"]),
]


def fit_of(name):
    for key, fit in FIT_RULES:
        if key in name:
            return fit
    return ["S3", "S4", "P3", "P4", "P5", "C1", "C2"]


def write_js(path, key, payload):
    text = "/* 自动生成：改内容请改 tools/luogu-bank/build-plan-site.py */\n"
    text += "window.APP_DATA = window.APP_DATA || {};\n"
    text += "window.APP_DATA[%s] = %s;\n" % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(payload, ensure_ascii=False, indent=1))
    path.write_text(text, encoding="utf-8")
    return len(text)


def validate(courses, contests):
    """结构校验：阶段 id 唯一、字段齐全、赛事 fit 不引用不存在的阶段。"""
    known = set()
    for course, stages in courses.items():
        assert stages, "课程没有阶段：" + course
        ids = [s["id"] for s in stages]
        assert len(ids) == len(set(ids)), "阶段 id 重复：" + course
        for s in stages:
            assert s["points"], "%s %s 没有知识点" % (course, s["id"])
            assert s["math"], "%s %s 没有数学点" % (course, s["id"])
            assert isinstance(s.get("sessions"), int) and s["sessions"] >= 0, \
                "%s %s sessions 非法" % (course, s["id"])
        known.update(ids)
    bad = sorted({sid for c in contests for sid in c["fit"] if sid not in known})
    assert not bad, "赛事 fit 引用了不存在的阶段：" + ", ".join(bad)
    per_stage = {sid: 0 for sid in known}
    for c in contests:
        for sid in c["fit"]:
            per_stage[sid] += 1
    zero = [sid for sid, n in per_stage.items() if n == 0]
    if zero:
        print("warning: 这些阶段暂无对口赛事:", ", ".join(zero))
    return per_stage


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    for s in PY_STAGES:
        s.setdefault("desc", s.get("lead", ""))
    courses = {
        "图形化编程": [convert_legacy(s, "图形化编程") for s in OLD["STAGE_MAP"]["图形化编程"]],
        "Python": PY_STAGES,
        "C++": [convert_legacy(s, "C++") for s in OLD["STAGE_MAP"]["C++"]],
    }
    contests = []
    for c in OLD["CONTEST_DATA"]:
        c = dict(c)
        c["fit"] = fit_of(c["name"])
        c["month"] = str(c.get("month", "")) + "月"
        contests.append(c)
    per_stage = validate(courses, contests)

    sizes = {}
    sizes["graphic.js"] = write_js(DATA / "graphic.js", "图形化编程", {"stages": courses["图形化编程"]})
    sizes["python.js"] = write_js(DATA / "python.js", "Python", {"stages": courses["Python"]})
    sizes["cpp.js"] = write_js(DATA / "cpp.js", "C++", {"stages": courses["C++"]})
    sizes["contest.js"] = write_js(DATA / "contest.js", "contests", contests)

    old = OLD_HTML.read_text(encoding="utf-8")
    head = old[:old.index("</head>") + len("</head>")]
    # standalone 版不依赖外部字体，避免离线或网络受限时字体回退导致行距错乱
    head = "\n".join(
        line for line in head.splitlines()
        if "fonts.googleapis.com" not in line and "fonts.gstatic.com" not in line
    )
    css = (SITE / "extra2.css").read_text(encoding="utf-8")
    head = head.replace("    </style>\n</head>",
                        "    </style>\n    <style>\n" + css + "\n    </style>\n</head>", 1)
    assert "extra2" not in head and "/* ---------- 阶段卡" in head, "样式注入失败"

    main_js = (SITE / "main2.js").read_text(encoding="utf-8")
    scripts = ("    <script src=\"data/graphic.js\"></script>\n"
               "    <script src=\"data/python.js\"></script>\n"
               "    <script src=\"data/cpp.js\"></script>\n"
               "    <script src=\"data/contest.js\"></script>\n"
               "    <script>\n" + main_js + "\n    </script>\n")

    html = head + "\n" + PAGE_HEAD + scripts + "</body>\n</html>\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(html, encoding="utf-8")

    inline = html
    for name in ("graphic.js", "python.js", "cpp.js", "contest.js"):
        src = '<script src="data/%s"></script>' % name
        assert src in inline, "找不到脚本标签 " + src
        body = (DATA / name).read_text(encoding="utf-8")
        inline = inline.replace(src, "<script>\n" + body + "\n    </script>", 1)
    (OUT / "index.standalone.html").write_text(inline, encoding="utf-8")

    print("data:", sizes)
    print("index.html:", len(html.encode("utf-8")), "bytes / standalone:",
          len(inline.encode("utf-8")), "bytes")
    for name, stages in courses.items():
        print(name, [(s["id"], s["sessions"], len(s["points"]), len(s["math"]), len(s["tips"])) for s in stages],
              "次课合计:", sum(s["sessions"] for s in stages))
    print("赛事:", len(contests), "阶段覆盖:", per_stage)


if __name__ == "__main__":
    main()
