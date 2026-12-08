/* ============================================================
 * 学生学习规划报告 · 渲染逻辑（数据在 data/*.js）
 * 模板只管版式，换课程内容只改 data/ 下的文件
 * ============================================================ */

const DATA = window.APP_DATA || {};
const COURSES = Object.keys(DATA);
const LUOGU = 'https://www.luogu.com.cn/problem/';
const STORAGE_KEY = 'learningPlanDraftV4';
const PROGRESS_KEY = 'learningPlanProgressV4';

let presentMode = false;
let presentStep = 0;

/* ---------------- 小工具 ---------------- */
function esc(s) {
    return String(s === undefined || s === null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function stageList(course) {
    return (DATA[course] && DATA[course].stages) ? DATA[course].stages : [];
}

function stageIndex(course, id) {
    return stageList(course).findIndex(s => s.id === id);
}

function getStage(course, id) {
    return stageList(course).find(s => s.id === id) || null;
}

function unitsOf(stage) {
    if (!stage) return [];
    if (stage.units && stage.units.length) return stage.units;
    return [{
        id: '', name: '', sessions: stage.sessions || 0, goal: '',
        points: stage.points || [], math: stage.math || [], code: ''
    }];
}

/* ---------------- 时间推算 ---------------- */
function readStart() {
    const v = document.getElementById('startDate').value;
    if (!v) return null;
    const d = new Date(v + 'T00:00:00');
    return isNaN(d.getTime()) ? null : d;
}

function freqNo() {
    const v = parseInt(document.getElementById('weeklyFreq').value, 10);
    return v === 2 ? 2 : 1;
}

function fmtDate(d) {
    return (d.getMonth() + 1) + '/' + d.getDate();
}

/** 依次给每个阶段/单元分配第几次课与日期 */
function buildSchedule(course) {
    const start = readStart();
    const freq = freqNo();
    const stages = stageList(course);
    const map = {};
    let k = 0;
    stages.forEach(st => {
        const units = unitsOf(st);
        let sFirst = null, sLast = null;
        units.forEach((u, ui) => {
            const n = u.sessions || 0;
            const firstK = k + 1;
            k += n;
            const rec = { from: firstK, to: k };
            if (start && n > 0) {
                rec.start = new Date(start.getTime() + Math.floor((firstK - 1) / freq) * 7 * 86400000);
                rec.end = new Date(start.getTime() + Math.floor((k - 1) / freq) * 7 * 86400000);
                if (!sFirst) sFirst = rec.start;
                sLast = rec.end;
            }
            map[(st.id || '') + '|' + (u.id || ui)] = rec;
        });
        map[st.id] = { from: 1, to: k, start: sFirst, end: sLast, sessions: k };
    });
    // 重算每个阶段的起止（阶段内所有单元的并集）
    stages.forEach(st => {
        const units = unitsOf(st);
        let from = null, to = null, s = null, e = null;
        units.forEach((u, ui) => {
            const rec = map[(st.id || '') + '|' + (u.id || ui)];
            if (!rec) return;
            if (from === null) from = rec.from;
            to = rec.to;
            if (rec.start && (!s || rec.start < s)) s = rec.start;
            if (rec.end && (!e || rec.end > e)) e = rec.end;
        });
        map[st.id] = { from, to, start: s, end: e };
    });
    map.total = k;
    return map;
}

function rangeText(rec) {
    if (!rec || rec.from === null || rec.from === undefined) return '';
    if (rec.start && rec.end) return fmtDate(rec.start) + ' – ' + fmtDate(rec.end);
    return '';
}

/* ---------------- 进度勾选 ---------------- */
function loadProgress() {
    try { return JSON.parse(localStorage.getItem(PROGRESS_KEY) || '{}'); } catch (e) { return {}; }
}
function saveProgress(p) {
    try { localStorage.setItem(PROGRESS_KEY, JSON.stringify(p)); } catch (e) { }
}
function isDone(course, unitId) {
    return !!loadProgress()[course + '|' + unitId];
}
function toggleDone(course, unitId, on) {
    const p = loadProgress();
    if (on) p[course + '|' + unitId] = 1; else delete p[course + '|' + unitId];
    saveProgress(p);
}

/* ---------------- 渲染：知识点 ---------------- */
function pidChips(pids) {
    if (!pids || !pids.length) return '';
    return '<span class="pid-chips">' + pids.map(p =>
        '<a class="pid" href="' + LUOGU + esc(p) + '" target="_blank" rel="noopener">' + esc(p) + '</a>'
    ).join('') + '</span>';
}

function renderPoints(points, blockId) {
    if (!points || !points.length) return '';
    const lis = points.map((p, i) => {
        const isObj = p && typeof p === 'object';
        const title = isObj ? p.title : p;
        const desc = isObj ? (p.desc || '') : '';
        const pid = isObj && p.pid ? [p.pid] : (isObj && p.pids ? p.pids : []);
        return '<li class="kp-item" data-prefix="' + blockId + '" data-index="' + i + '">'
            + '<span class="kp-bullet"></span>'
            + '<div class="kp-text"><div class="kp-title">' + esc(title) + pidChips(pid) + '</div>'
            + (desc ? '<div class="kp-desc">' + esc(desc) + '</div>' : '')
            + '</div></li>';
    }).join('');
    return '<ul class="kp-list">' + lis + '</ul>';
}

function renderMath(math, blockId) {
    if (!math || !math.length) return '';
    const lis = math.map((m, i) => {
        const isObj = m && typeof m === 'object';
        const title = isObj ? m.title : m;
        const desc = isObj ? (m.desc || '') : '';
        const grade = isObj && m.grade ? '<span class="grade-badge">' + esc(m.grade) + '</span>' : '';
        return '<li class="kp-item is-math" data-prefix="' + blockId + '-m" data-index="' + i + '">'
            + '<span class="kp-bullet"></span>'
            + '<div class="kp-text"><div class="kp-title">' + esc(title) + grade + '</div>'
            + (desc ? '<div class="kp-desc">' + esc(desc) + '</div>' : '')
            + '</div></li>';
    }).join('');
    return '<div class="kp-group"><div class="kp-group-title">数学知识点 <span class="kp-total">'
        + math.length + '</span></div><ul class="kp-list">' + lis + '</ul></div>';
}

/* ---------------- 渲染：单元 ---------------- */
function renderUnit(course, stage, unit, ui, sched, depth) {
    const rec = sched[(stage.id || '') + '|' + (unit.id || ui)] || {};
    const pids = (unit.points || []).map(p => p && p.pid).filter(Boolean);
    const done = unit.id ? isDone(course, unit.id) : false;
    const check = unit.id
        ? '<label class="unit-check"><input type="checkbox" data-course="' + esc(course)
          + '" data-unit="' + esc(unit.id) + '"' + (done ? ' checked' : '') + '> 已讲完</label>'
        : '';
    const range = rangeText(rec);
    const meta = [unit.sessions ? unit.sessions + ' 次课' : '', pids.length ? pids.length + ' 题' : '',
        range].filter(Boolean).join(' · ');

    return '<div class="unit-card' + (done ? ' is-done' : '') + '">'
        + '<div class="unit-head">'
        + (unit.id ? '<span class="unit-id">' + esc(unit.id) + '</span>' : '')
        + '<span class="unit-name">' + esc(unit.name || stage.name) + '</span>'
        + '<span class="unit-meta">' + esc(meta) + '</span>' + check
        + '</div>'
        + (unit.goal ? '<div class="unit-goal">' + esc(unit.goal) + '</div>' : '')
        + renderPoints(unit.points, (stage.id || 'x') + '-' + (unit.id || ui))
        + (unit.code ? '<pre class="code-block"><code>' + esc(unit.code) + '</code></pre>' : '')
        + (depth === 0 ? renderMath(unit.math, stage.id) : '')
        + '</div>';
}

/* ---------------- 渲染：阶段卡 ---------------- */
function renderStageCard(course, stage, status, sched) {
    const idx = stageIndex(course, stage.id);
    const total = stageList(course).length;
    const units = unitsOf(stage);
    const rec = sched[stage.id] || {};
    const pidCount = units.reduce((n, u) => n + ((u.points || []).filter(p => p && p.pid).length), 0);
    const sessions = units.reduce((n, u) => n + (u.sessions || 0), 0);
    const metaBits = [
        sessions ? sessions + ' 次课' : '',
        pidCount ? pidCount + ' 题' : '',
        rangeText(rec)
    ].filter(Boolean).join(' · ');

    const outline = (stage.outline && stage.outline.length)
        ? '<ul class="stage-outline">' + stage.outline.map(t => '<li>' + esc(t) + '</li>').join('') + '</ul>'
        : '';

    const unitHtml = units.length
        ? '<div class="unit-list">' + units.map((u, i) => renderUnit(course, stage, u, i, sched, 0)).join('') + '</div>'
        : '';

    // 无单元结构时（图形化 / C++），数学点在阶段层统一渲染
    const mathHtml = (stage.units && stage.units.length) ? '' : renderMath(stage.math, stage.id);

    return '<div class="stage-block is-' + status + '">'
        + '<div class="stage-block-header">'
        + '<span class="stage-block-tag">' + esc(status === 'current' ? '在读阶段' : status === 'completed' ? '已完成阶段' : '下一阶段') + '</span>'
        + '<span class="stage-block-name">' + esc(stage.name) + '<span class="stage-id">' + esc(stage.id) + '</span></span>'
        + '<span class="stage-block-meta">' + esc(metaBits) + '</span>'
        + '<span class="stage-block-pos">第 ' + (idx + 1) + ' / ' + total + ' 阶段</span>'
        + '</div>'
        + '<div class="stage-block-desc">' + esc(stage.desc || '') + '</div>'
        + outline
        + unitHtml
        + mathHtml
        + '</div>';
}

/* ---------------- 渲染：三个阶段区块 ---------------- */
function renderStageSections() {
    const course = document.getElementById('studyCourse').value;
    const current = document.getElementById('currentStage').value;
    const idx = stageIndex(course, current);

    const prevSec = document.getElementById('prevStageSection');
    const prevBox = document.getElementById('prevStageContainer');
    const prevHint = document.getElementById('prevStageHint');
    const currHint = document.getElementById('currStageHint');
    const nextSec = document.getElementById('nextStageSection');
    const nextBox = document.getElementById('nextStageContainer');
    const nextHint = document.getElementById('nextStageHint');
    const currBox = document.getElementById('currStageContainer');

    if (!course || idx < 0) {
        prevSec.style.display = 'none';
        nextSec.style.display = 'none';
        prevBox.innerHTML = '';
        nextBox.innerHTML = '';
        currBox.innerHTML = '<div class="stage-block"><div class="stage-block-desc" style="margin:8px 0 0;">'
            + '请先选择学习课程与当前阶段，下方将自动呈现各阶段知识点。</div></div>';
        prevHint.textContent = ''; currHint.textContent = ''; nextHint.textContent = '';
        return;
    }

    const stages = stageList(course);
    const sched = buildSchedule(course);

    // 在读
    const curr = stages[idx];
    currBox.innerHTML = renderStageCard(course, curr, 'current', sched);
    currHint.textContent = curr.id + ' · 共 ' + stages.length + ' 个阶段';

    // 已完成
    if (idx > 0) {
        prevSec.style.display = '';
        prevBox.innerHTML = renderStageCard(course, stages[idx - 1], 'completed', sched);
        prevHint.textContent = '上一阶段：' + stages[idx - 1].id + ' ' + stages[idx - 1].name;
    } else {
        prevSec.style.display = 'none';
        prevBox.innerHTML = '';
        prevHint.textContent = '已是第一阶段，无已完成阶段';
    }

    // 下一阶段
    if (idx < stages.length - 1) {
        nextSec.style.display = '';
        nextBox.innerHTML = renderStageCard(course, stages[idx + 1], 'next', sched);
        nextHint.textContent = '下一阶段：' + stages[idx + 1].id + ' ' + stages[idx + 1].name;
    } else {
        nextSec.style.display = 'none';
        nextBox.innerHTML = '';
        nextHint.textContent = '已是最终阶段，无下一阶段规划';
    }

    bindProgress();
    renderContestSection();

    if (presentMode) renderPresent();
}

function bindProgress() {
    document.querySelectorAll('.unit-check input').forEach(cb => {
        cb.addEventListener('change', () => {
            toggleDone(cb.dataset.course, cb.dataset.unit, cb.checked);
            const card = cb.closest('.unit-card');
            if (card) card.classList.toggle('is-done', cb.checked);
            toast(cb.checked ? '已标记为讲完' : '已取消标记');
        });
    });
}

/* ---------------- 课程 / 阶段联动 ---------------- */
function updateStageOptions() {
    const course = document.getElementById('studyCourse').value;
    const stageSel = document.getElementById('currentStage');
    const prev = stageSel.value;

    stageSel.innerHTML = '';
    const ph = document.createElement('option');
    ph.value = '';
    ph.textContent = course ? '请选择当前阶段' : '请先选择学习课程';
    stageSel.appendChild(ph);

    stageList(course).forEach(st => {
        const opt = document.createElement('option');
        opt.value = st.id;
        opt.textContent = st.id + ' · ' + st.name;
        stageSel.appendChild(opt);
    });

    if (prev && [...stageSel.options].some(o => o.value === prev)) stageSel.value = prev;
}

/* ---------------- 竞赛规划 ---------------- */
function renderContestSection() {
    const box = document.getElementById('contestContainer');
    if (!box) return;
    const course = document.getElementById('studyCourse').value;
    const current = document.getElementById('currentStage').value;
    const now = new Date();
    const month = now.getMonth() + 1;
    const year = now.getFullYear();
    const half = month <= 6 ? '上半年' : '下半年';
    const hint = document.getElementById('contestHint');
    if (hint) hint.textContent = '当前 ' + year + ' 年 ' + month + ' 月 · ' + half;

    const all = (window.APP_DATA && window.APP_DATA.contests) || [];
    if (!all.length) { box.innerHTML = '<div class="contest-empty">暂无赛事数据</div>'; return; }

    const stages = stageList(course);
    const i = stageIndex(course, current);
    const mine = new Set();
    if (i >= 0) {
        mine.add(stages[i].id);
        if (i + 1 < stages.length) mine.add(stages[i + 1].id);
    }

    const showAll = document.getElementById('contestAll') && document.getElementById('contestAll').checked;
    const inHalf = all.filter(c => (half === '上半年' ? c.month <= 6 : c.month > 6));
    const list = inHalf.filter(c => showAll || !c.fit || !c.fit.length || c.fit.some(f => mine.has(f)));
    const hidden = inHalf.length - list.length;

    const groups = {};
    list.forEach(c => { (groups[c.month] = groups[c.month] || []).push(c); });
    const months = Object.keys(groups).map(Number).sort((a, b) => a - b);

    const items = months.map(m => groups[m].map(c => {
        const fit = (c.fit && c.fit.length) ? '<span class="contest-fit">' + c.fit.join(' / ') + '</span>' : '';
        const lvl = c.level ? '<span class="contest-level">' + esc(c.level) + '</span>' : '';
        return '<div class="contest-item">'
            + '<div class="contest-month">' + m + '<small>月</small></div>'
            + '<div class="contest-body"><div class="contest-name">' + esc(c.name) + '</div>'
            + '<div class="contest-meta"><span class="contest-org">' + esc(c.org) + '</span>' + lvl + fit + '</div>'
            + '</div></div>';
    }).join('')).join('');

    const toggle = '<label class="contest-toggle"><input type="checkbox" id="contestAll"'
        + (showAll ? ' checked' : '') + '> 显示全部赛事</label>';

    box.innerHTML = '<div class="contest-timeline">'
        + '<div class="contest-half">' + year + ' 年 ' + half + '（' + (half === '上半年' ? '1-6' : '7-12') + ' 月）'
        + '</div>'
        + '<div class="contest-sub">按当前阶段过滤 · 显示 ' + list.length + ' 项'
        + (hidden > 0 ? '（另有 ' + hidden + ' 项与当前阶段无关，可勾选查看）' : '') + toggle + '</div>'
        + (list.length ? '<div class="contest-list">' + items + '</div>'
            : '<div class="contest-empty">当前阶段暂无匹配赛事，可勾选「显示全部赛事」查看。</div>')
        + '<div class="contest-note">以上赛事以主办方当年官方通知为准，报名时间与组别请关注赛事官网。</div>'
        + '</div>';

    const cb = document.getElementById('contestAll');
    if (cb) cb.addEventListener('change', renderContestSection);
}

/* ---------------- 讲解模式 ---------------- */
function presentSteps() {
    const course = document.getElementById('studyCourse').value;
    const id = document.getElementById('currentStage').value;
    const i = stageIndex(course, id);
    const stages = stageList(course);
    const steps = [];
    if (i < 0) return steps;

    const name = document.getElementById('studentName').value.trim();
    const grade = document.getElementById('studentGrade').value.trim();
    const sched = buildSchedule(course);
    steps.push({
        kind: 'summary', title: '学生情况与整体安排',
        html: renderSummaryCard(course, stages[i], sched, name, grade)
    });
    if (i > 0) steps.push({ kind: 'stage', title: '已完成阶段 · ' + stages[i - 1].name, stage: stages[i - 1], status: 'completed', sched });
    steps.push({ kind: 'stage', title: '在读阶段 · ' + stages[i].name, stage: stages[i], status: 'current', sched });
    if (i + 1 < stages.length) steps.push({ kind: 'stage', title: '下一阶段 · ' + stages[i + 1].name, stage: stages[i + 1], status: 'next', sched });
    steps.push({ kind: 'contest', title: '竞赛与考级安排' });
    return steps;
}

function renderSummaryCard(course, stage, sched, name, grade) {
    const total = sched.total || 0;
    const all = sched[stageList(course)[stageList(course).length - 1].id] || {};
    const endTxt = all.end ? (all.end.getFullYear() + ' 年 ' + (all.end.getMonth() + 1) + ' 月') : '（未填开课日期）';
    const rows = [
        ['学生', (name || '（未填姓名）') + (grade ? ' · ' + grade : '')],
        ['课程', course],
        ['当前阶段', stage.id + ' · ' + stage.name],
        ['总课时', total + ' 次课'],
        ['预计结课', endTxt]
    ];
    return '<div class="present-summary">'
        + rows.map(r => '<div class="ps-row"><span class="ps-k">' + esc(r[0]) + '</span>'
            + '<span class="ps-v">' + esc(r[1]) + '</span></div>').join('')
        + '</div>'
        + '<div class="present-lead">' + esc(stage.desc || '') + '</div>'
        + ((stage.outline && stage.outline.length)
            ? '<ul class="stage-outline">' + stage.outline.map(t => '<li>' + esc(t) + '</li>').join('') + '</ul>' : '');
}

function renderPresent() {
    const overlay = document.getElementById('presentOverlay');
    if (!overlay) return;
    const steps = presentSteps();
    if (!steps.length) return;
    if (presentStep >= steps.length) presentStep = steps.length - 1;
    const step = steps[presentStep];

    let body = '';
    if (step.kind === 'stage') {
        body = renderStageCard(document.getElementById('studyCourse').value, step.stage, step.status, step.sched);
    } else if (step.kind === 'summary') {
        body = step.html;
    } else {
        body = renderContestSummary();
    }

    document.getElementById('presentContent').innerHTML = body;
    document.getElementById('presentStep').textContent = (presentStep + 1) + ' / ' + steps.length;
    document.getElementById('presentTitle').textContent = step.title;
}

function renderContestSummary() {
    const all = (window.APP_DATA && window.APP_DATA.contests) || [];
    const now = new Date();
    const half = now.getMonth() + 1 <= 6 ? '上半年' : '下半年';
    const list = all.filter(c => (half === '上半年' ? c.month <= 6 : c.month > 6));
    const groups = {};
    list.forEach(c => { (groups[c.month] = groups[c.month] || []).push(c); });
    const months = Object.keys(groups).map(Number).sort((a, b) => a - b);
    return '<div class="contest-timeline"><div class="contest-half">' + now.getFullYear() + ' 年 ' + half + '赛事</div>'
        + '<div class="contest-sub">共 ' + list.length + ' 项，按时间排列</div>'
        + '<div class="contest-list">' + months.map(m => groups[m].map(c =>
            '<div class="contest-item"><div class="contest-month">' + m + '<small>月</small></div>'
            + '<div class="contest-body"><div class="contest-name">' + esc(c.name) + '</div>'
            + '<div class="contest-meta"><span class="contest-org">' + esc(c.org) + '</span>'
            + (c.fit && c.fit.length ? '<span class="contest-fit">' + c.fit.join(' / ') + '</span>' : '')
            + '</div></div></div>').join('')).join('') + '</div></div>';
}

function enterPresent() {
    const course = document.getElementById('studyCourse').value;
    if (!course || stageIndex(course, document.getElementById('currentStage').value) < 0) {
        toast('请先选择课程与当前阶段');
        return;
    }
    presentMode = true;
    presentStep = 0;
    document.body.classList.add('mode-present');
    renderPresent();
}

function exitPresent() {
    presentMode = false;
    document.body.classList.remove('mode-present');
}

function stepPresent(delta) {
    const steps = presentSteps();
    const next = presentStep + delta;
    if (next < 0) return;
    if (next >= steps.length) { exitPresent(); toast('讲解结束'); return; }
    presentStep = next;
    renderPresent();
}

document.addEventListener('keydown', e => {
    if (!presentMode) {
        if (e.key === 'p' || e.key === 'P') { if (!e.target.matches('input,select,textarea')) enterPresent(); }
        return;
    }
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); stepPresent(1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); stepPresent(-1); }
    else if (e.key === 'Escape') { exitPresent(); }
});

/* ---------------- 草稿 ---------------- */
const FORM_FIELDS = ['studentName', 'studentGrade', 'studyCourse', 'currentStage',
    'startDate', 'weeklyFreq', 'mathLevel', 'goalType'];

let saveTimer = null;
function saveDraft() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
        const data = {};
        FORM_FIELDS.forEach(id => {
            const el = document.getElementById(id);
            if (el) data[id] = el.value;
        });
        try { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)); } catch (e) { }
    }, 400);
}

function restoreDraft() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {
            const data = JSON.parse(raw);
            FORM_FIELDS.forEach(id => {
                const el = document.getElementById(id);
                if (el && data[id] !== undefined) el.value = data[id];
            });
        }
    } catch (e) { }
    updateStageOptions();
    const cur = document.getElementById('currentStage');
    if (cur.value) { /* 保留草稿中的阶段 */ }
    renderStageSections();
}

function clearDraft() {
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) { }
}

/* ---------------- 绑定 ---------------- */
document.getElementById('studyCourse').addEventListener('change', () => {
    updateStageOptions(); renderStageSections(); saveDraft();
});
document.getElementById('currentStage').addEventListener('change', () => {
    renderStageSections(); saveDraft();
});
['studentName', 'studentGrade', 'startDate'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('input', () => { renderStageSections(); saveDraft(); });
});
['weeklyFreq', 'mathLevel', 'goalType'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', () => { renderStageSections(); saveDraft(); });
});

/* ---------------- 锁定 / 打印 ---------------- */
function lockForm() {
    const required = ['studentName', 'studentGrade', 'studyCourse', 'currentStage'];
    for (const id of required) {
        const el = document.getElementById(id);
        if (!el.value.trim()) { toast('请填写所有必填项！'); el.focus(); return; }
    }
    document.querySelectorAll('#formCard input, #formCard select, #formCard textarea')
        .forEach(el => { el.disabled = true; });
    clearDraft();
    const card = document.getElementById('formCard');
    card.classList.add('is-locked');
    const btn = document.getElementById('lockBtn');
    btn.disabled = true;
    btn.textContent = '已确定';
    document.querySelector('.form-header h2').textContent = '学习规划 · 已确定';
    document.querySelector('.form-header p').textContent =
        '本页规划已锁定，仅供查阅讲解 · 刷新页面可开始新一期填写';
    toast('规划已确定，页面已锁定');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ---------------- 轻提示 ---------------- */
let toastTimer = null;
function toast(msg) {
    let el = document.getElementById('appToast');
    if (!el) {
        el = document.createElement('div');
        el.id = 'appToast';
        el.className = 'toast';
        document.body.appendChild(el);
    }
    el.textContent = msg;
    requestAnimationFrame(() => el.classList.add('show'));
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2400);
}
const showToast = toast;

/* ---------------- 初始化 ---------------- */
restoreDraft();
