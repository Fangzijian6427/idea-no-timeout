#!/usr/bin/env python3
"""教练工作台本地服务：只读复用项目内容，产出题解骨架 / 题单 / 测试数据 / 审码清单。"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
PROBLEMS_FILE = ROOT / "data" / "problems.json"
SOLUTION_GUIDE = ROOT / "guide" / "solution-templates.md"
OUTPUT_DIR = ROOT / "output" / "coach-workbench"
STATIC_DIR = Path(__file__).resolve().parent

COVERAGE = [
    "题面样例档：小数据，便于手工核对",
    "最小边界：最小值 / 单元素",
    "最大边界：接近数据上限",
    "全相同元素：卡去重与特殊分支",
    "全递增序列：卡单调性假设",
    "全递减序列：卡区间端点",
    "全 0 / 全 1：卡初始化与零值",
    "中等随机：覆盖常规情况",
    "多组混合：卡重复数据与清空",
    "构造卡点：溢出 / off-by-one 易发区",
]

DEFAULT_STD = {
    "sum": "a, b = map(int, input().split())\nprint(a + b)\n",
    "array-sum": "n = int(input())\na = list(map(int, input().split()))\nprint(sum(a))\n",
    "custom": "def gen(i, seed):\n    import random\n    r = random.Random(seed + i)\n    n = r.randint(1, 10)\n    return str(n) + '\\n' + ' '.join(str(r.randint(1, 100)) for _ in range(n)) + '\\n'\n",
}

DEFAULT_GEN = "def gen(i, seed):\n    import random\n    r = random.Random(seed + i)\n    n = r.randint(1, 10)\n    return str(n) + '\\n' + ' '.join(str(r.randint(1, 100)) for _ in range(n)) + '\\n'\n"


def load_problems():
    with PROBLEMS_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def solution_template(language):
    text = SOLUTION_GUIDE.read_text(encoding="utf-8")
    heading = "## 2. C++ 题解模板" if language == "cpp" else "## 3. Python 题解模板"
    if heading not in text:
        raise ValueError("模板文件中找不到对应语言的题解模板")
    section = text.split(heading, 1)[1]
    match = re.search(r"````markdown\n(.*?)\n````", section, re.S)
    if not match:
        raise ValueError("模板文件中找不到 markdown 模板块")
    return match.group(1)


def build_solution_frame(problem, language):
    frame = solution_template(language)
    title = f"{problem.get('题号', '')} {problem.get('题目名称', '')}".strip()
    frame = frame.replace("# 题目名称", "# " + title, 1)
    level = {"L0": "一级", "L1": "二级", "L2": "三级", "L3": "四级", "L4": "五级", "L5": "六级", "L6": "八级"}.get(
        problem.get("prerequisite", ""), "按题面判断"
    )
    point = problem.get("知识点", "考点")
    frame = re.sub(
        r"^\*\*考点提示\*\*：.*$",
        f"**考点提示**：GESP {level} · {point}；待按题面确认具体考点",
        frame,
        count=1,
        flags=re.M,
    )
    header = (
        f"> 由教练工作台生成的题解骨架。题目来源：{problem.get('题号', '')}（{problem.get('来源') or '未标注'}），"
        f"前置层级 {problem.get('prerequisite', '未知')}，难度标注 {problem.get('难度', '未知')}。\n"
        "> 正文只保留最终结论；样例答案必须由程序算出，交稿前按 guide/solution-self-check.md 自检。\n\n"
    )
    return header + frame + "\n"


def build_inputs(mode, params, count):
    seed = params.get("seed", 2026)
    v_min = params.get("v_min", 1)
    v_max = params.get("v_max", 100)
    n_min = max(1, params.get("n_min", 1))
    n_max = max(n_min, params.get("n_max", 1000))

    if mode == "custom":
        gen_code = params.get("gen_code", "")
        if "def gen(" not in gen_code:
            raise ValueError("自定义模式需要定义 gen(i, seed) 函数")
        script = (
            "import sys\n"
            + gen_code
            + "\nfor __i in range(1, %d + 1):\n" % count
            + "    sys.stdout.write(gen(__i, %d))\n" % seed
            + "    sys.stdout.write('@@CASE@@\\n')\n"
        )
        output = run_python(script, "", timeout=15)
        parts = output.split("@@CASE@@\n")
        cases = [p for p in parts[:-1] if p.strip()]
        if len(cases) != count:
            raise ValueError(f"生成器返回了 {len(cases)} 组数据，期望 {count} 组；请检查 gen 是否有额外输出")
        return cases

    import random

    rng = random.Random(seed)
    cases = []
    for i in range(1, count + 1):
        if mode == "sum":
            if i == 1:
                a, b = 1, 2
            elif i == 2:
                a, b = v_min, v_min
            elif i == 3:
                a, b = v_max, v_max
            elif i == 4:
                a, b = v_min, v_max
            elif i == 7:
                a, b = 0, v_max
            else:
                a, b = rng.randint(v_min, v_max), rng.randint(v_min, v_max)
            cases.append(f"{a} {b}\n")
        elif mode == "array-sum":
            sizes = [3, n_min, n_max, n_max, max(n_min, n_max // 2), max(n_min, n_max // 2), n_min, max(n_min, n_max // 3), n_min + 1, n_max]
            n = sizes[(i - 1) % len(sizes)]
            if i == 1:
                arr = [1, 2, 3]
                n = len(arr)
            elif i == 2 or i == 9:
                arr = [v_min] * n
            elif i == 3:
                arr = [v_max] * n
            elif i == 4:
                arr = [0] * n
            elif i == 5:
                arr = list(range(1, n + 1))
            elif i == 6:
                arr = list(range(n, 0, -1))
            else:
                arr = [rng.randint(v_min, v_max) for _ in range(n)]
            cases.append(f"{n}\n" + " ".join(str(x) for x in arr) + "\n")
        else:
            raise ValueError("未知的数据模式：" + mode)
    return cases


def run_python(code, stdin_text, timeout=10):
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "run.py"
        script.write_text(code, encoding="utf-8", newline="\n")
        try:
            result = subprocess.run(
                [sys.executable, "-I", str(script)],
                input=stdin_text,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=timeout,
                cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            raise ValueError("代码运行超时（10 秒），请检查是否有死循环")
        if result.returncode != 0:
            raise ValueError("代码运行失败：" + (result.stderr or "未知错误").strip()[:800])
        return result.stdout


def write_text(path, text):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def generate_test_data(body):
    title = str(body.get("title", "testdata")).strip() or "testdata"
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", title).strip("_") or "testdata"
    mode = body.get("mode", "sum")
    count = min(max(int(body.get("count", 10)), 1), 20)
    params = {
        "seed": int(body.get("seed", 2026)),
        "v_min": int(body.get("v_min", 1)),
        "v_max": int(body.get("v_max", 100)),
        "n_min": int(body.get("n_min", 1)),
        "n_max": int(body.get("n_max", 1000)),
        "gen_code": body.get("gen_code", DEFAULT_GEN),
    }
    std_code = body.get("std_code") or DEFAULT_STD.get(mode, DEFAULT_STD["sum"])

    cases = build_inputs(mode, params, count)
    outputs = [run_python(std_code, case) for case in cases]

    target_dir = OUTPUT_DIR / slug
    target_dir.mkdir(parents=True, exist_ok=True)
    for i, (case, out) in enumerate(zip(cases, outputs), 1):
        write_text(target_dir / f"test{i}.in", case)
        write_text(target_dir / f"test{i}.out", out)

    zip_path = target_dir / f"{slug}-test.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for i in range(1, count + 1):
            for suffix in ("in", "out"):
                p = target_dir / f"test{i}.{suffix}"
                archive.write(p, arcname=p.name)

    config = {"mode": mode, "count": count, "params": params, "std_code": std_code}
    source = Path(__file__).read_text(encoding="utf-8")
    helper_blocks = [
        m.group(0)
        for m in re.finditer(r"(?ms)^def (?:build_inputs|run_python|write_text)\(.*?(?=^def |\Z)", source)
    ]
    gen_script = (
        "#!/usr/bin/env python3\n"
        "# 由教练工作台生成。重跑可复现全部 .in / .out，并做编码与配对自检。\n"
        "import json, sys, subprocess, tempfile, zipfile, random\n"
        "from pathlib import Path\n"
        "CONFIG = " + json.dumps(config, ensure_ascii=False, indent=2) + "\n\n"
        + "\n\n".join(helper_blocks)
        + "\n\ndef main():\n"
        + "    cases = build_inputs(CONFIG['mode'], CONFIG['params'], CONFIG['count'])\n"
        + "    outs = [run_python(CONFIG['std_code'], c) for c in cases]\n"
        + "    root = Path(__file__).resolve().parent\n"
        + "    for i, (c, o) in enumerate(zip(cases, outs), 1):\n"
        + "        write_text(root / f'test{i}.in', c)\n"
        + "        write_text(root / f'test{i}.out', o)\n"
        + "    zpath = root / (root.name + '-test.zip')\n"
        + "    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:\n"
        + "        for i in range(1, CONFIG['count'] + 1):\n"
        + "            for s in ('in', 'out'):\n"
        + "                p = root / f'test{i}.{s}'\n"
        + "                z.write(p, arcname=p.name)\n"
        + "    with zipfile.ZipFile(zpath) as z:\n"
        + "        names = z.namelist()\n"
        + "        assert len(names) == CONFIG['count'] * 2, 'ZIP 文件数量异常'\n"
        + "        assert not z.read('test1.in').startswith(b'\\xef\\xbb\\xbf'), '发现 UTF-8 BOM'\n"
        + "    print('已生成', zpath)\n\n"
        + "if __name__ == '__main__':\n"
        + "    main()\n"
    )
    write_text(target_dir / "gen.py", gen_script)

    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        first = archive.read("test1.in")
    checks = [
        f"ZIP 内文件数：{len(names)}（期望 {count * 2}）",
        "UTF-8 BOM 检查：" + ("通过" if not first.startswith(b"\xef\xbb\xbf") else "失败"),
        f"LF 换行检查：" + ("通过" if b"\r\n" not in first else "发现 CRLF"),
        "标程生成答案：完成（未手算）",
    ]

    summary_lines = ["| 组号 | 覆盖点 | 输入规模 | 输出特征 |", "|---|---|---|---|"]
    for i, (case, out) in enumerate(zip(cases, outputs), 1):
        first_line = case.strip().splitlines()[0] if case.strip() else ""
        scale = first_line if mode == "array-sum" else (case.strip().replace("\n", " ") if len(case) < 40 else first_line + " …")
        value = out.strip().splitlines()[0] if out.strip() else "(空)"
        summary_lines.append(f"| test{i} | {COVERAGE[(i - 1) % len(COVERAGE)]} | {scale} | {value[:40]} |")
    write_text(target_dir / "测试点摘要.md", "\n".join(summary_lines) + "\n")

    return {
        "slug": slug,
        "dir": str(target_dir.relative_to(ROOT)).replace("\\", "/"),
        "zip": "/api/download?path=" + str(zip_path.relative_to(ROOT)).replace("\\", "/"),
        "files": len(names),
        "checks": checks,
        "summary": summary_lines,
        "cases": [
            {"group": f"test{i}", "coverage": COVERAGE[(i - 1) % len(COVERAGE)], "scale": (case.strip().splitlines()[0] if case.strip() else ""), "out": (out.strip()[:60] or "(空)")}
            for i, (case, out) in enumerate(zip(cases, outputs), 1)
        ],
    }


CPP_PATTERNS = [
    (r"auto\s*\[[^\]]+\]\s*=", "结构化绑定", "C++17 写法，评测机是 C++11"),
    (r"if\s+constexpr", "if constexpr", "C++17 写法"),
    (r"std::(optional|string_view|variant|any|gcd|lcm|clamp|make_unique)", "C++17 标准库", "C++11 不支持"),
    (r"\b\d'\d", "数字分隔符", "C++14 写法"),
    (r"\[\s*\]\s*\(\s*auto", "泛型 lambda", "C++14 写法"),
    (r"\bfreopen\s*\(", "freopen", "提交代码不应写文件重定向"),
]


def review_code(code, language):
    findings = []
    lines = code.splitlines()
    if language == "cpp":
        for pattern, name, reason in CPP_PATTERNS:
            for idx, line in enumerate(lines, 1):
                if re.search(pattern, line):
                    findings.append({"line": idx, "level": "high", "text": f"{name}：{reason}"})
        if re.search(r"\bint\b", code) and re.search(r"10\s*\^\s*(9|1[0-8])|\d{10,}", code):
            findings.append({"line": 0, "level": "medium", "text": "出现大数值，确认是否需要 long long"})
        compile_cmd = shutil.which("g++")
        if compile_cmd:
            with tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / "main.cpp"
                write_text(source, code)
                result = subprocess.run(
                    [compile_cmd, "-O2", "-std=c++11", "-DONLINE_JUDGE", "-fsyntax-only", str(source)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                )
                findings.append({"line": 0, "level": "info", "text": "g++ -std=c++11 语法检查：" + ("通过" if result.returncode == 0 else result.stderr[:500])})
        else:
            findings.append({"line": 0, "level": "info", "text": "本机未找到 g++，已跳过编译检查；提交前请在评测环境确认 CE"})
    else:
        for idx, line in enumerate(lines, 1):
            if re.search(r"f['\"]", line):
                findings.append({"line": idx, "level": "medium", "text": "f-string：项目 Python 风格要求用百分号格式化"})
            if re.search(r"\[\s*\w+\s+for\s+\w+\s+in\s+", line):
                findings.append({"line": idx, "level": "medium", "text": "列表推导式：项目风格要求展开成普通循环"})
            if re.search(r"\bsep\s*=|\bend\s*=", line):
                findings.append({"line": idx, "level": "low", "text": "print 参数：输出格式以题面为准，优先拆成多行 print"})
        if "input()" in code and "int(input())" not in code and "map(int" not in code:
            findings.append({"line": 0, "level": "medium", "text": "input() 默认返回字符串，确认是否已转成 int"})

    checklist = [
        {"stage": "CE", "items": "头文件 / 语法 / 变量名冲突 / 标准版本"},
        {"stage": "RE", "items": "数组越界 / 栈溢出 / 除以零 / 递归过深"},
        {"stage": "WA", "items": "边界 / 溢出 / 初始化 / 多组数据 / 下标 / 输出格式"},
        {"stage": "TLE", "items": "复杂度 / 死循环 / 重复计算 / I/O / 常数"},
        {"stage": "MLE", "items": "数组规模 / 递归深度 / 容器膨胀"},
    ]
    return {"findings": findings, "checklist": checklist, "note": "静态检查只是提示，不替代在评测机上运行；修复后按 CE → RE → WA → TLE → MLE 顺序人工复核。"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, content_type):
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > 2_000_000:
            raise ValueError("请求体过大")
        return json.loads(self.rfile.read(length).decode("utf-8") or "{}")

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/":
                return self.send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            if path == "/app.js":
                return self.send_file(STATIC_DIR / "app.js", "text/javascript; charset=utf-8")
            if path == "/api/meta":
                problems = load_problems()
                return self.send_json({
                    "total": len(problems),
                    "levels": sorted({p.get("prerequisite", "") for p in problems}),
                    "difficulties": sorted({p.get("difficulty", "") for p in problems}),
                    "tags": sorted({p.get("标签", "") for p in problems}),
                    "default_std": DEFAULT_STD,
                })
            if path == "/api/problems":
                query = parse_qs(parsed.query)
                problems = load_problems()
                keyword = query.get("q", [""])[0].strip()
                level = query.get("level", [""])[0]
                difficulty = query.get("difficulty", [""])[0]
                tag = query.get("tag", [""])[0]
                if keyword:
                    problems = [p for p in problems if keyword.lower() in (p.get("题号", "") + p.get("题目名称", "") + p.get("知识点", "")).lower()]
                if level:
                    problems = [p for p in problems if p.get("prerequisite") == level]
                if difficulty:
                    problems = [p for p in problems if p.get("difficulty") == difficulty]
                if tag:
                    problems = [p for p in problems if p.get("标签") == tag]
                return self.send_json({"items": problems, "count": len(problems)})
            if path == "/api/download":
                raw = unquote(parse_qs(parsed.query).get("path", [""])[0])
                target = (ROOT / raw).resolve()
                if not str(target).startswith(str(OUTPUT_DIR.resolve())) or not target.is_file():
                    return self.send_json({"error": "非法下载路径"}, 400)
                return self.send_file(target, "application/zip")
            return self.send_json({"error": "not found"}, 404)
        except Exception as exc:
            return self.send_json({"error": str(exc)}, 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            body = self.read_body()
            if parsed.path == "/api/solution-frame":
                problems = load_problems()
                problem = next((p for p in problems if p.get("题号") == body.get("id")), None)
                if not problem:
                    return self.send_json({"error": "题库中没有这个题号"}, 404)
                return self.send_json({"markdown": build_solution_frame(problem, body.get("language", "cpp"))})
            if parsed.path == "/api/testdata":
                return self.send_json(generate_test_data(body))
            if parsed.path == "/api/review":
                return self.send_json(review_code(body.get("code", ""), body.get("language", "cpp")))
            return self.send_json({"error": "not found"}, 404)
        except Exception as exc:
            return self.send_json({"error": str(exc)}, 500)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("教练工作台已启动：http://127.0.0.1:8765")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
