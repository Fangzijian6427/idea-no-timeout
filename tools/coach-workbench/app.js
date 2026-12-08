const $ = (id) => document.getElementById(id);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const state = { meta: null, rows: [], all: [], selected: new Set(), plan: "" };

async function api(path, options) {
  const res = await fetch(path, options);
  const data = await res.json();
  if (!res.ok || data.error) throw new Error(data.error || "请求失败");
  return data;
}

function post(path, body) {
  return api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
}

function download(filename, text) {
  const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function fillSelect(el, values) {
  el.innerHTML = '<option value="">全部</option>' + values.filter(Boolean).map((v) => `<option value="${esc(v)}">${esc(v)}</option>`).join("");
}

function showError(el, message) {
  el.textContent = message;
  el.classList.remove("hidden");
}

async function loadMeta() {
  state.meta = await api("/api/meta");
  $("meta-pill").textContent = "题库 " + state.meta.total + " 题";
  $("stat-total").textContent = state.meta.total;
  fillSelect($("level"), state.meta.levels);
  fillSelect($("difficulty"), state.meta.difficulties);
  fillSelect($("tag"), state.meta.tags);
  $("td-std").value = state.meta.default_std.sum;
  $("td-gen").value = state.meta.default_std.custom;
  const all = await api("/api/problems");
  state.all = all.items;
  $("solution-problem").innerHTML = state.all
    .map((p) => `<option value="${esc(p["题号"])}">${esc(p["题号"])} · ${esc(p["题目名称"])}（${esc(p.prerequisite)}）</option>`)
    .join("");
  await queryProblems();
}

async function queryProblems() {
  const params = new URLSearchParams();
  ["q", "level", "difficulty", "tag"].forEach((k) => {
    const v = $(k).value.trim();
    if (v) params.set(k, v);
  });
  const data = await api("/api/problems?" + params.toString());
  state.rows = data.items;
  $("stat-result").textContent = data.count;
  $("problem-rows").innerHTML = data.items.length
    ? data.items.map((p) => {
        const id = esc(p["题号"]);
        return `<tr>
          <td><input type="checkbox" data-id="${id}" ${state.selected.has(id) ? "checked" : ""}></td>
          <td>${id}</td><td class="name" title="${esc(p["题目名称"])}">${esc(p["题目名称"])}</td>
          <td>${esc(p["难度"])}</td><td>${esc(p["知识点"])}</td><td>${esc(p["标签"])}</td>
          <td>${esc(p.prerequisite)}</td><td>${esc(p.time_limit)}</td>
        </tr>`;
      }).join("")
    : '<tr><td colspan="8" class="muted">没有匹配的题目</td></tr>';
  document.querySelectorAll("#problem-rows input[type=checkbox]").forEach((box) => {
    box.addEventListener("change", () => {
      if (box.checked) state.selected.add(box.dataset.id);
      else state.selected.delete(box.dataset.id);
      $("stat-picked").textContent = state.selected.size;
    });
  });
}

function buildPlan() {
  const picked = state.rows.filter((p) => state.selected.has(p["题号"]));
  if (!picked.length) return "";
  const title = $("plan-title").value.trim() || "题单";
  const lines = [
    "# " + title,
    "",
    "> 由 oi-coach-v2 教练工作台生成 · 共 " + picked.length + " 题",
    "",
    "| 序号 | 题号 | 题目 | 难度 | 知识点 | 标签 | 前置层级 |",
    "|---|---|---|---|---|---|---|",
  ];
  picked.forEach((p, i) => {
    lines.push(`| ${i + 1} | ${p["题号"]} | ${p["题目名称"]} | ${p["难度"]} | ${p["知识点"]} | ${p["标签"]} | ${p.prerequisite} |`);
  });
  lines.push("", "## 使用建议", "", "- 按前置层级顺序练习，不越级使用未学过的算法。", "- 每题先独立尝试，再对照题解；提交后按 CE → RE → WA → TLE → MLE 顺序排查。");
  return lines.join("\n") + "\n";
}

async function init() {
  document.querySelectorAll("nav button").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("nav button").forEach((b) => b.classList.toggle("active", b === btn));
      ["bank", "solution", "review", "testdata"].forEach((name) => {
        $("tab-" + name).classList.toggle("hidden", name !== btn.dataset.tab);
      });
    });
  });

  $("btn-query").addEventListener("click", () => queryProblems().catch((e) => alert(e.message)));
  $("q").addEventListener("keydown", (e) => { if (e.key === "Enter") queryProblems().catch((err) => alert(err.message)); });
  $("btn-all").addEventListener("click", () => {
    state.rows.forEach((p) => state.selected.add(p["题号"]));
    $("stat-picked").textContent = state.selected.size;
    queryProblems();
  });
  $("btn-clear").addEventListener("click", () => {
    state.selected.clear();
    $("stat-picked").textContent = 0;
    queryProblems();
  });
  $("btn-plan").addEventListener("click", () => {
    state.plan = buildPlan();
    $("plan-output").value = state.plan || "请先勾选题目。";
  });
  $("btn-copy-plan").addEventListener("click", async () => {
    if (!state.plan) return alert("请先生成题单");
    await navigator.clipboard.writeText(state.plan);
    $("btn-copy-plan").textContent = "已复制";
    setTimeout(() => { $("btn-copy-plan").textContent = "复制"; }, 1500);
  });
  $("btn-download-plan").addEventListener("click", () => {
    if (!state.plan) return alert("请先生成题单");
    download(($("plan-title").value.trim() || "题单") + ".md", state.plan);
  });

  $("btn-solution").addEventListener("click", async () => {
    $("solution-error").classList.add("hidden");
    try {
      const data = await post("/api/solution-frame", { id: $("solution-problem").value, language: $("solution-lang").value });
      $("solution-output").value = data.markdown;
    } catch (e) { showError($("solution-error"), e.message); }
  });
  $("btn-download-solution").addEventListener("click", () => {
    if (!$("solution-output").value) return alert("请先生成骨架");
    download($("solution-problem").value + "-题解骨架.md", $("solution-output").value);
  });

  $("btn-review").addEventListener("click", async () => {
    const box = $("review-result");
    box.innerHTML = '<p class="muted">检查中…</p>';
    try {
      const data = await post("/api/review", { code: $("review-code").value, language: $("review-lang").value });
      const findings = data.findings.length
        ? `<ul class="findings">${data.findings.map((f) => `<li><span class="${esc(f.level)}">[${esc(f.level)}]</span> ${f.line ? "第 " + f.line + " 行：" : ""}${esc(f.text)}</li>`).join("")}</ul>`
        : '<div class="ok">静态检查未发现明显问题；仍需按下面的清单人工复核。</div>';
      const rows = data.checklist.map((c) => `<tr><td>${esc(c.stage)}</td><td>${esc(c.items)}</td><td>待人工确认</td></tr>`).join("");
      box.innerHTML = findings + '<div class="table-wrap"><table><thead><tr><th>阶段</th><th>检查项</th><th>状态</th></tr></thead><tbody>' + rows + "</tbody></table></div>" + `<p class="muted" style="margin-top:10px">${esc(data.note)}</p>`;
    } catch (e) { box.innerHTML = `<div class="error">${esc(e.message)}</div>`; }
  });

  $("td-mode").addEventListener("change", () => {
    const mode = $("td-mode").value;
    $("td-gen-field").classList.toggle("hidden", mode !== "custom");
    if (state.meta && state.meta.default_std[mode]) $("td-std").value = state.meta.default_std[mode];
  });
  $("btn-testdata").addEventListener("click", async () => {
    $("td-error").classList.add("hidden");
    $("td-result").innerHTML = "";
    $("td-status").textContent = "生成中…";
    const body = {
      title: $("td-title").value,
      mode: $("td-mode").value,
      count: Number($("td-count").value),
      seed: Number($("td-seed").value),
      v_min: Number($("td-vmin").value),
      v_max: Number($("td-vmax").value),
      n_min: Number($("td-nmin").value),
      n_max: Number($("td-nmax").value),
      std_code: $("td-std").value,
      gen_code: $("td-gen").value,
    };
    try {
      const data = await post("/api/testdata", body);
      $("td-status").textContent = "已生成 " + data.files + " 个文件";
      const checks = data.checks.map((c) => `<span class="check">${esc(c)}</span>`).join("");
      const rows = data.cases.map((c) => `<tr><td>${esc(c.group)}</td><td>${esc(c.coverage)}</td><td>${esc(c.scale)}</td><td>${esc(c.out)}</td></tr>`).join("");
      $("td-result").innerHTML =
        `<div class="ok"><a href="${esc(data.zip)}" download>下载 ${esc(data.slug)}-test.zip</a> · 目录 ${esc(data.dir)}（含 gen.py 与测试点摘要.md）</div>` +
        '<div class="checks">' + checks + "</div>" +
        '<div class="table-wrap"><table><thead><tr><th>组号</th><th>覆盖点</th><th>输入规模</th><th>输出特征</th></tr></thead><tbody>' + rows + "</tbody></table></div>";
    } catch (e) {
      $("td-status").textContent = "";
      showError($("td-error"), e.message);
    }
  });

  try { await loadMeta(); } catch (e) { alert("加载失败：" + e.message); }
}

init();
