// 冒烟测试：最小 DOM stub 跑 data/*.js + 内联 main2.js，检查渲染与讲解模式。
// 用法：node tools/luogu-bank/smoke-test.mjs
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const root = path.resolve(import.meta.dirname, '..', '..');
const site = path.join(root, 'output', '学习规划报告');

class El {
    constructor(id = '', tag = 'div') {
        this.id = id; this.tagName = tag.toUpperCase(); this.children = [];
        this._html = ''; this.textContent = ''; this.value = ''; this.checked = false;
        this.disabled = false; this.dataset = {}; this.style = {};
        this.className = ''; this.listeners = {};
        this.classList = {
            _s: new Set(),
            add: (...c) => c.forEach(x => this.classList._s.add(x)),
            remove: (...c) => c.forEach(x => this.classList._s.delete(x)),
            toggle: (c, on) => { if (on === undefined) on = !this.classList._s.has(c); on ? this.classList._s.add(c) : this.classList._s.delete(c); return on; },
            contains: c => this.classList._s.has(c),
        };
    }
    set innerHTML(v) { this._html = String(v); if (v === '') this.children = []; }
    get innerHTML() { return this._html; }
    append(...kids) { this.children.push(...kids); }
    appendChild(k) { this.children.push(k); }
    get options() { return this.children; }
    addEventListener(t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); }
    removeEventListener() { }
    querySelector() { return null; }
    querySelectorAll() { return []; }
    closest() { return this; }
    focus() { }
}

const reg = new Map();
const h2 = new El(); const hp = new El();
const document = {
    body: new El('body', 'body'),
    getElementById(id) { if (!reg.has(id)) reg.set(id, new El(id)); return reg.get(id); },
    createElement(tag) { return new El('', tag); },
    querySelector(sel) { if (sel === '.form-header h2') return h2; if (sel === '.form-header p') return hp; return new El(); },
    querySelectorAll() { return []; },
    addEventListener(t, fn) { (document._l = document._l || {})[t] = fn; },
};
const store = new Map();
const localStorage = {
    getItem: k => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => store.set(k, String(v)),
    removeItem: k => store.delete(k),
};
const window = { APP_DATA: {}, print() { }, scrollTo() { } };
const ctx = vm.createContext({
    window, document, localStorage, console, Intl, Date, Math, JSON,
    setTimeout: (fn) => { if (fn) fn(); return 0; }, clearTimeout: () => { },
    requestAnimationFrame: fn => fn(), parseInt, parseFloat, isNaN, Number, String,
});

for (const f of ['graphic.js', 'python.js', 'cpp.js', 'contest.js']) {
    vm.runInContext(fs.readFileSync(path.join(site, 'data', f), 'utf8'), ctx, { filename: f });
}

const html = fs.readFileSync(path.join(site, 'index.html'), 'utf8');
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
vm.runInContext(blocks[blocks.length - 1], ctx, { filename: 'main2.js' });

const fail = [];
const check = (name, cond) => { if (!cond) fail.push(name); console.log((cond ? 'ok   ' : 'FAIL ') + name); };

check('四份数据已挂载', Object.keys(window.APP_DATA).length === 4);
const py = window.APP_DATA['Python'];
check('Python 5 个阶段', py.stages.length === 5);
check('26 次课', py.stages.reduce((n, s) => n + s.sessions, 0) === 26);
check('35 条学习要点', py.stages.reduce((n, s) => n + s.points.length, 0) === 35);
check('22 条数学知识点', py.stages.reduce((n, s) => n + s.math.length, 0) === 22);
check('每个阶段都有 lead', py.stages.every(s => s.lead));
check('没有题号残留', !JSON.stringify(py).includes('B20') && !JSON.stringify(py).includes('P10'));

document.getElementById('studentName').value = '小明';
document.getElementById('studentGrade').value = '三年级';
document.getElementById('studyCourse').value = 'Python';
ctx.updateStageOptions();
ctx.refresh();
check('阶段选项 6 项', document.getElementById('currentStage').children.length === 6);
document.getElementById('currentStage').value = 'P3';
ctx.refresh();

const ov = document.getElementById('overviewBox').innerHTML;
check('概况四块', (ov.match(/stat-tile/g) || []).length === 4);
check('概况提到小明', ov.includes('小明'));
check('路线条 5 段', (ov.match(/rail-item/g) || []).length === 5);
check('当前段高亮', ov.includes('rail-item is-now'));

const cur = document.getElementById('currStageContainer').innerHTML;
check('在读阶段是 P3 循环', cur.includes('循环结构') && cur.includes('约 8 次课'));
check('两栏结构', cur.includes('col-learn') && cur.includes('col-math'));
check('数学带年级', /grade-badge">4下/.test(cur));
check('无题号', !/B2\d{3}|P1\d{3}/.test(cur));
check('上一阶段 P2', document.getElementById('prevStageContainer').innerHTML.includes('选择结构'));
check('下一阶段 P4', document.getElementById('nextStageContainer').innerHTML.includes('列表'));
check('能做什么三卡', (document.getElementById('abilityBox').innerHTML.match(/ability-card/g) || []).length === 3);
check('下一步讲 C++', document.getElementById('abilityBox').innerHTML.includes('C++'));
check('竞赛有内容', document.getElementById('contestContainer').innerHTML.includes('contest-row'));
check('主办方已显示', document.getElementById('contestContainer').innerHTML.includes('主办：'));

// 图形化编程：阶段描述不再丢失，无课时数据时不留空标签，赛事空态有解释
document.getElementById('studyCourse').value = '图形化编程';
document.getElementById('currentStage').value = '';
ctx.refresh();
document.getElementById('currentStage').value = 'S2';
ctx.refresh();
const gCur = document.getElementById('currStageContainer').innerHTML;
check('图形化阶段描述已显示', gCur.includes('掌握循环与变量'));
check('数学说明与标题同栏', /class="math-name">[^<]*<span class="math-desc">/.test(gCur));
check('图形化无空课时标签', !gCur.includes('class="stage-meta"></span>'));
check('图形化笔误已修正', !JSON.stringify(window.APP_DATA['图形化编程']).includes('运行点击'));
check('图形化概况显示阶段数', document.getElementById('overviewBox').innerHTML.includes('全程 4 个阶段'));
check('图形化赛事空态有说明', document.getElementById('contestContainer').innerHTML.includes('暂无直接对口的赛事'));

// C++：跨阶段重复要点已清理，阶段描述已显示
document.getElementById('studyCourse').value = 'C++';
document.getElementById('currentStage').value = '';
ctx.refresh();
document.getElementById('currentStage').value = 'C2';
ctx.refresh();
const c2 = window.APP_DATA['C++'].stages.filter(s => s.id === 'C2')[0];
check('C++ 重复要点已清理', c2.points.filter(p => p.title === '程序控制结构综合应用').length === 0);
check('C++ 阶段描述已显示', document.getElementById('currStageContainer').innerHTML.includes('熟练使用流程控制与函数'));




ctx.lockForm();
check('锁定后标题变化', h2.textContent.includes('已确定'));

console.log(fail.length ? '\nFAILED: ' + fail.join(', ') : '\nSMOKE TEST PASSED');
process.exit(fail.length ? 1 : 0);
