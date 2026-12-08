/* ============================================================
 * 学生学习规划报告 · 逻辑（阶段级：讲「学什么」，不列题目）
 * 依赖 data/*.js 里的 window.APP_DATA
 * ============================================================ */
const FORM_FIELDS = ['studentName', 'studentGrade', 'studyCourse', 'currentStage'];
const STORAGE_KEY = 'learningPlanDraftV6';
let lastCourse = null;

const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function stagesOf(course) {
    const d = window.APP_DATA[course];
    return (d && d.stages) || [];
}

/* ---------------- 概况 ---------------- */
function renderOverview() {
    const box = $('overviewBox');
    if (!box) return;
    const course = $('studyCourse').value;
    const cur = $('currentStage').value;
    const name = $('studentName').value.trim() || '这位同学';
    const grade = $('studentGrade').value.trim();
    const list = stagesOf(course);
    const i = list.findIndex(s => s.id === cur);

    if (!course || i < 0) {
        box.innerHTML = '<div class="empty-hint">先选好课程和当前阶段，这里会自动生成学习概况。</div>';
        return;
    }
    const tiles = [
        ['学习课程', course],
        ['当前阶段', list[i].id + ' · ' + list[i].name + '（第 ' + (i + 1) + '/' + list.length + ' 段）'],
    ];

    const stageDesc = (list[i].lead || list[i].desc || '').replace(/[。！？]$/, '');
    const lead = course === 'Python'
        ? esc(name) + (grade ? '（' + esc(grade) + '）' : '') + ' 现在处在 Python 课程的「' + esc(list[i].name) +
          '」阶段。Python 这一段只做一件事：把编程的语法和思维方式铺平——看得懂、写得出、想得清楚。' +
          '等这一段走完，再进入 C++ 学真正的算法与数据结构。'
        : esc(name) + (grade ? '（' + esc(grade) + '）' : '') + ' 现在处在 ' + esc(course) + ' 的「' +
          esc(list[i].name) + '」阶段。' + (stageDesc ? '这一阶段：' + esc(stageDesc) + '。' : '') +
          '走完这一段，再进入下一段。';

    box.innerHTML =
        '<div class="stat-row">' + tiles.map(t =>
            '<div class="stat-tile"><div class="stat-k">' + esc(t[0]) + '</div><div class="stat-v">' + esc(t[1]) + '</div></div>'
        ).join('') + '</div>' +
        '<p class="overview-lead">' + lead + '</p>' +
        renderRail(list, i);
}

function renderRail(list, i) {
    if (!list.length) return '';
    return '<div class="route-rail">' + list.map((s, k) => {
        const cls = k < i ? 'is-done' : (k === i ? 'is-now' : '');
        return '<div class="rail-item ' + cls + '">' +
            '<span class="rail-id">' + esc(s.id) + '</span>' +
            '<span class="rail-name">' + esc(s.name) + '</span>' +
            '<span class="rail-state">' + (k < i ? '已完成' : (k === i ? '在读' : '待学')) + '</span>' +
            '</div>';
    }).join('') + '</div>';
}

/* 首/末阶段会隐藏 03、05，重新编号为连续序号 */
function renumberSections() {
    let n = 1;
    document.querySelectorAll('.form-section').forEach(sec => {
        if (sec.style && sec.style.display === 'none') return;
        const num = sec.querySelector('.section-number');
        if (!num) return;
        num.textContent = String(n).padStart(2, '0');
        n += 1;
    });
}

/* ---------------- 阶段卡 ---------------- */
function stageCard(s, role) {
    const roleText = { completed: '已完成阶段', current: '在读阶段', next: '下一阶段' }[role] || '';
    const lead = s.lead || s.desc || '';
    const pts = (s.points || []).map((p, k) =>
        '<li class="learn-item">' +
        '<span class="pt-num">' + String(k + 1).padStart(2, '0') + '</span>' +
        '<div class="pt-body"><span class="pt-title">' + esc(p.title) + '</span>' +
        (p.desc ? '<span class="pt-desc">' + esc(p.desc) + '</span>' : '') + '</div></li>').join('');
    // math-desc 必须嵌在 math-name 内：作为兄弟节点时它会占满 flex 宽度，把标题挤成 0 宽
    const math = (s.math || []).map(m =>
        '<div class="math-chip"><span class="math-name">' + esc(m.title) +
        (m.desc ? '<span class="math-desc">' + esc(m.desc) + '</span>' : '') + '</span>' +
        (m.grade ? '<span class="grade-badge">' + esc(m.grade) + '</span>' : '') + '</div>').join('');

    return '<article class="stage-card role-' + role + '">' +
        '<div class="stage-card-head">' +
            (roleText ? '<span class="stage-role">' + roleText + '</span>' : '') +
            '<span class="stage-id">' + esc(s.id) + '</span>' +
            '<h3 class="stage-name">' + esc(s.name) + '</h3>' +
            (s.sessions ? '<span class="stage-meta">约 ' + s.sessions + ' 次课</span>' : '') +
        '</div>' +
        (lead ? '<p class="stage-lead">' + esc(lead) + '</p>' : '') +
        '<div class="stage-cols">' +
            '<section class="col-learn"><h4 class="col-title">这个阶段学会什么</h4><ol class="learn-list">' + pts + '</ol></section>' +
            '<section class="col-math"><h4 class="col-title">同时用到的数学</h4><div class="math-grid">' +
                (math || '<div class="empty-hint">—</div>') + '</div>' + '</section>' +
        '</div>' +
        '</article>';
}

function renderStages() {
    const course = $('studyCourse').value;
    const cur = $('currentStage').value;
    const list = stagesOf(course);
    const i = list.findIndex(s => s.id === cur);

    const prevSec = $('prevStageSection'), nextSec = $('nextStageSection');
    const prevBox = $('prevStageContainer'), currBox = $('currStageContainer'), nextBox = $('nextStageContainer');
    const prevHint = $('prevStageHint'), currHint = $('currStageHint'), nextHint = $('nextStageHint');

    prevBox.innerHTML = ''; nextBox.innerHTML = ''; currBox.innerHTML = '';
    prevHint.textContent = ''; currHint.textContent = ''; nextHint.textContent = '';

    if (i < 0) {
        prevSec.style.display = 'none';
        nextSec.style.display = 'none';
        currBox.innerHTML = '<div class="empty-hint">请先选择课程与当前阶段。</div>';
        renumberSections();
        return;
    }

    currBox.innerHTML = stageCard(list[i], 'current');
    currHint.textContent = '第 ' + (i + 1) + ' / ' + list.length + ' 阶段';

    if (i > 0) {
        prevSec.style.display = '';
        prevBox.innerHTML = stageCard(list[i - 1], 'completed');
        prevHint.textContent = '上一阶段：' + list[i - 1].id + ' ' + list[i - 1].name;
    } else {
        prevSec.style.display = 'none';
    }

    if (i + 1 < list.length) {
        nextSec.style.display = '';
        nextBox.innerHTML = stageCard(list[i + 1], 'next');
        nextHint.textContent = '下一阶段：' + list[i + 1].id + ' ' + list[i + 1].name;
    } else {
        nextSec.style.display = 'none';
    }
    renumberSections();
}

/* ---------------- 竞赛（全年赛事直接全部显示，无需勾选） ---------------- */
function renderContest() {
    const box = $('contestContainer');
    if (!box) return;
    const all = (window.APP_DATA.contests || []);
    const hint = $('contestHint');
    if (hint) hint.textContent = '全年赛事 ' + all.length + ' 项';

    if (!all.length) { box.innerHTML = '<div class="empty-hint">暂无赛事数据</div>'; return; }
    box.innerHTML = '<div class="contest-list">' + all.map(c => {
        const lv = c.level || '';
        const lvCls = /国家级/.test(lv) ? ' lv-national' : (/省级/.test(lv) ? ' lv-provincial' : '');
        return '<div class="contest-row"><span class="contest-month">' + esc(c.month || '') + '</span>' +
        '<div class="contest-main"><span class="contest-name">' + esc(c.name) + '</span>' +
        (c.org ? '<span class="contest-org">主办：' + esc(c.org) + '</span>' : '') + '</div>' +
        (lv ? '<span class="contest-fit' + lvCls + '">' + esc(lv) + '</span>' : '') + '</div>';
    }).join('') + '</div>';
}

/* ---------------- 表单：草稿 / 锁定 ---------------- */
function updateStageOptions() {
    const course = $('studyCourse').value;
    const sel = $('currentStage');
    const prev = sel.value;
    sel.innerHTML = '';
    const ph = document.createElement('option');
    ph.value = '';
    ph.textContent = course ? '请选择当前阶段' : '请先选择学习课程';
    sel.appendChild(ph);
    stagesOf(course).forEach(s => {
        const o = document.createElement('option');
        o.value = s.id;
        o.textContent = s.id + ' · ' + s.name;
        sel.appendChild(o);
    });
    if (prev && stagesOf(course).some(s => s.id === prev)) sel.value = prev;
}

function saveDraft() {
    const data = {};
    FORM_FIELDS.forEach(id => { const el = $(id); if (el) data[id] = el.value; });
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)); } catch (e) { }
}

function restoreDraft() {
    let data = {};
    try { data = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch (e) { }
    FORM_FIELDS.forEach(id => { const el = $(id); if (el && data[id] != null) el.value = data[id]; });
    // 阶段要等课程选项建好之后再回填，这里只把值交出去
    return data.currentStage || '';
}

function refresh() {
    const course = $('studyCourse').value;
    if (course !== lastCourse) {
        updateStageOptions();
        lastCourse = course;
    }
    renderOverview();
    renderStages();
    renderContest();
    saveDraft();
}

/* ---------------- 初始化 ---------------- */
let refreshTimer = null;
function debouncedRefresh() {
    clearTimeout(refreshTimer);
    refreshTimer = setTimeout(refresh, 160);
}

document.addEventListener('DOMContentLoaded', function () {
    const savedStage = restoreDraft();
    updateStageOptions();
    const sel = $('currentStage');
    const course = $('studyCourse').value;
    if (savedStage && sel && stagesOf(course).some(s => s.id === savedStage)) {
        sel.value = savedStage;
    }
    lastCourse = course;
    refresh();

    FORM_FIELDS.forEach(id => {
        const el = $(id);
        if (!el) return;
        // 下拉框立即响应；文本输入防抖，避免每敲一个字就重建整页
        el.addEventListener('input', el.tagName === 'SELECT' ? refresh : debouncedRefresh);
        el.addEventListener('change', refresh);
    });
});
