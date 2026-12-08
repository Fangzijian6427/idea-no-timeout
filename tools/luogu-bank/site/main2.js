/* ============================================================
 * 学生学习规划报告 · 逻辑（阶段级：讲「学什么」，不列题目）
 * 依赖 data/*.js 里的 window.APP_DATA
 * ============================================================ */
const FORM_FIELDS = ['studentName', 'studentGrade', 'studyCourse', 'currentStage'];
const STORAGE_KEY = 'learningPlanDraftV6';
let lastCourse = null;

const $ = id => document.getElementById(id);
const MATH_NOTE = '数学还没学到也不用担心：课上先用起来，等数学课讲到时孩子会觉得「这个我见过」。';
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
    const total = list.reduce((n, s) => n + (s.sessions || 0), 0);
    const done = list.slice(0, i).reduce((n, s) => n + (s.sessions || 0), 0);

    const tiles = [
        ['学习课程', course],
        ['当前阶段', list[i].id + ' · ' + list[i].name + '（第 ' + (i + 1) + '/' + list.length + ' 段）'],
        ['学习节奏', total ? '全程约 ' + total + ' 次课' : '按阶段推进 · 共 ' + list.length + ' 个阶段'],
        ['每次时长', '90 分钟'],
    ];

    const stageDesc = (list[i].lead || list[i].desc || '').replace(/[。！？]$/, '');
    const lead = course === 'Python'
        ? esc(name) + (grade ? '（' + esc(grade) + '）' : '') + ' 现在处在 Python 课程的「' + esc(list[i].name) +
          '」阶段。Python 这一段只做一件事：把编程的语法和思维方式铺平——看得懂、写得出、想得清楚。' +
          '等这一段走完，再进入 C++ 学真正的算法与数据结构。'
        : esc(name) + (grade ? '（' + esc(grade) + '）' : '') + ' 现在处在 ' + esc(course) + ' 的「' +
          esc(list[i].name) + '」阶段。' + (stageDesc ? '这一阶段：' + esc(stageDesc) + '。' : '') +
          '走完这一段，再进入下一段。';

    const progressNote = total
        ? (done ? '<p class="overview-note">已经走过约 ' + done + ' 次课，接下来还有 ' + (total - done) + ' 次课。</p>' : '')
        : '<p class="overview-note">本课程共 ' + list.length + ' 个阶段，当前是第 ' + (i + 1) + ' 段。</p>';

    box.innerHTML =
        '<div class="stat-row">' + tiles.map(t =>
            '<div class="stat-tile"><div class="stat-k">' + esc(t[0]) + '</div><div class="stat-v">' + esc(t[1]) + '</div></div>'
        ).join('') + '</div>' +
        '<p class="overview-lead">' + lead + '</p>' +
        renderRail(list, i) + progressNote;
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
function stageCard(s, role, mathNote) {
    const roleText = { completed: '已完成阶段', current: '在读阶段', next: '下一阶段' }[role] || '';
    const lead = s.lead || s.desc || '';
    const tips = (s.tips || []).filter(Boolean);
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
                (math || '<div class="empty-hint">—</div>') + '</div>' +
                (mathNote ? '<p class="math-note">' + esc(mathNote) + '</p>' : '') + '</section>' +
        '</div>' +
        (tips.length ? '<div class="stage-tips"><h5>给家长的话</h5><ul>' +
            tips.map(t => '<li>' + esc(t) + '</li>').join('') + '</ul></div>' : '') +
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

    const note = MATH_NOTE;
    currBox.innerHTML = stageCard(list[i], 'current', note);
    currHint.textContent = '第 ' + (i + 1) + ' / ' + list.length + ' 阶段';

    if (i > 0) {
        prevSec.style.display = '';
        prevBox.innerHTML = stageCard(list[i - 1], 'completed', note);
        prevHint.textContent = '上一阶段：' + list[i - 1].id + ' ' + list[i - 1].name;
    } else {
        prevSec.style.display = 'none';
    }

    if (i + 1 < list.length) {
        nextSec.style.display = '';
        nextBox.innerHTML = stageCard(list[i + 1], 'next', note);
        nextHint.textContent = '下一阶段：' + list[i + 1].id + ' ' + list[i + 1].name;
    } else {
        nextSec.style.display = 'none';
    }
    renumberSections();
}

/* ---------------- 学完能做什么 ---------------- */
function renderAbility() {
    const box = $('abilityBox');
    if (!box) return;
    const course = $('studyCourse').value;
    const isPy = course === 'Python';
    const list = stagesOf(course);
    const i = list.findIndex(s => s.id === $('currentStage').value);
    const isLast = i >= 0 && i === list.length - 1;
    const cards = isPy ? [
        ['能独立写出来', ['读入数据、算一算、按格式输出', '用 if 处理各种情况', '用循环做重复和累加', '遍历列表、统计、找最大最小', '处理一段文字、写一个小函数']],
        ['能看懂并说清楚', ['别人写的几十行小程序', '报错信息指的是哪一行、哪个词', '一段代码在解决什么问题、大概怎么走']],
        ['这个阶段不做', ['复杂算法与数据结构', '从零设计一个完整程序', '竞赛级题目——这些留给 C++']],
    ] : [
        ['能独立完成', [
            '独立搭出课堂上要求的作品或程序',
            '遇到问题先自己找原因，再问老师',
            '能讲清楚自己做的每一步在干什么',
        ]],
        [isLast ? '课程路线' : '下一阶段', isLast
            ? ['已完成本课程的全部阶段', '可以进入下一门课程或竞赛方向']
            : ['按课程路线继续往上走', '打好基础后再进入算法部分']],
        ['给家长的建议', ['课后不用加量，跟着课堂节奏即可', '多让孩子讲一遍思路，比多做两道题有用']],
    ];
    box.innerHTML = '<div class="ability-grid">' + cards.map(c =>
        '<div class="ability-card"><h4>' + esc(c[0]) + '</h4><ul>' +
        c[1].map(x => '<li>' + esc(x) + '</li>').join('') + '</ul></div>').join('') + '</div>' +
        (isPy
            ? '<div class="next-cpp"><h4>学完之后，为什么是 C++</h4>' +
              '<p>Python 这半年解决的是「把话说通」：语法少、门槛低，孩子先建立「我能让电脑听话」的信心。' +
              '但真正讲算法与数据结构、真正能参加竞赛的，是 C++ —— 它的数学要求更高、逻辑更完整。' +
              '如果一上来就学 C++，很多孩子会在大量做题里失去兴趣；所以先用 Python 把思维铺平，再转 C++，' +
              '这时候孩子的数学基础也更扎实，接得住。</p></div>'
            : '');
}

/* ---------------- 竞赛 ---------------- */
/* 当前阶段没有对口赛事时，告诉家长「从哪一段开始有」 */
function upcomingHint(course, cur) {
    const list = stagesOf(course);
    const i = list.findIndex(s => s.id === cur);
    const all = window.APP_DATA.contests || [];
    for (let k = i + 1; k >= 0 && k < list.length; k++) {
        const n = all.filter(c => (c.fit || []).indexOf(list[k].id) >= 0).length;
        if (n) {
            return '这一阶段以打基础为主，暂不建议参赛；到 ' + list[k].id + '（' + list[k].name + '）后，有 ' + n + ' 项赛事可以报名。';
        }
    }
    return '这一阶段暂无对口赛事，可勾选「显示全部」了解全年安排。';
}

function renderContest() {
    const box = $('contestContainer');
    if (!box) return;
    const all = (window.APP_DATA.contests || []);
    const course = $('studyCourse').value;
    const cur = $('currentStage').value;
    const hint = $('contestHint');
    const showAll = $('contestAll') && $('contestAll').checked;

    let list = all;
    if (course && cur && !showAll) {
        list = all.filter(c => (c.fit || []).indexOf(cur) >= 0);
    }
    if (hint) hint.textContent = course && cur
        ? (showAll ? '显示全部 ' + all.length + ' 项' : '与当前阶段相关的 ' + list.length + ' 项')
        : '共 ' + all.length + ' 项';

    if (!all.length) { box.innerHTML = '<div class="empty-hint">暂无赛事数据</div>'; return; }
    const emptyMsg = !course || !cur
        ? '选好课程和当前阶段后，这里会筛出相关赛事。'
        : upcomingHint(course, cur);
    box.innerHTML = '<label class="contest-toggle"><input type="checkbox" id="contestAll"' +
        (showAll ? ' checked' : '') + ' onchange="renderContest()"> 显示全部赛事</label>' +
        (list.length ? '<div class="contest-list">' + list.map(c => {
            const lv = c.level || '';
            const lvCls = /国家级/.test(lv) ? ' lv-national' : (/省级/.test(lv) ? ' lv-provincial' : '');
            return '<div class="contest-row"><span class="contest-month">' + esc(c.month || '') + '</span>' +
            '<div class="contest-main"><span class="contest-name">' + esc(c.name) + '</span>' +
            (c.org ? '<span class="contest-org">主办：' + esc(c.org) + '</span>' : '') + '</div>' +
            (lv ? '<span class="contest-fit' + lvCls + '">' + esc(lv) + '</span>' : '') + '</div>';
        }).join('') + '</div>' : '<div class="empty-hint">' + emptyMsg + '</div>');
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
    if ($('formCard') && $('formCard').classList.contains('is-locked')) return;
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
    renderAbility();
    renderContest();
    saveDraft();
}

function lockForm() {
    const name = $('studentName').value.trim();
    const grade = $('studentGrade').value.trim();
    const course = $('studyCourse').value;
    const cur = $('currentStage').value;
    if (!name || !grade || !course || !cur) {
        toast('请先填写姓名、年级，并选好课程与阶段');
        return;
    }
    document.querySelectorAll('#formCard input:not(#contestAll), #formCard select, #formCard textarea')
        .forEach(el => { el.disabled = true; });
    $('formCard').classList.add('is-locked');
    $('lockBtn').disabled = true;
    $('lockBtn').textContent = '已 确 定';
    document.querySelector('.form-header h2').textContent = '学习规划 · 已确定';
    document.querySelector('.form-header p').textContent = '如需修改，刷新页面后重新填写即可。';
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) { }
    window.scrollTo({ top: 0, behavior: 'smooth' });
    toast('已生成学习规划');
}

let toastTimer = null;
function toast(msg) {
    let el = $('appToast');
    if (!el) {
        el = document.createElement('div');
        el.id = 'appToast';
        el.className = 'toast';
        document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2400);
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
