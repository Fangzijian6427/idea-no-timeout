// 从旧版 index.html 中抽取课程数据（STAGE_MAP / 名称 / 描述 / 知识点库 / 竞赛表），
// 存成 JSON，供 build-plan-site.py 重新组织成 data/*.js。只做一次性迁移。
import fs from 'node:fs';

const src = 'C:\\Users\\fangz\\Desktop\\临时\\index.html';
const out = process.argv[2] || 'tools/luogu-bank/_old_data.json';
const html = fs.readFileSync(src, 'utf8');

const start = html.indexOf('const STAGE_MAP');
const end = html.indexOf('/* ============================================================\n         * 工具函数');
if (start < 0 || end < 0) throw new Error('anchor not found');

const code = html.slice(start, end);
const fn = new Function(code + '\nreturn {STAGE_MAP, STAGE_NAMES, STAGE_DESCRIPTIONS, KNOWLEDGE_BASE, CONTEST_DATA};');
const data = fn();
fs.writeFileSync(out, JSON.stringify(data, null, 1), 'utf8');

const kb = data.KNOWLEDGE_BASE;
console.log('courses:', Object.keys(kb).join(','));
for (const c of Object.keys(kb)) console.log(' ', c, '=>', Object.keys(kb[c]).join(','),
  '| items:', Object.values(kb[c]).map(s => (s.classroom || []).length + '/' + (s.math || []).length).join(' '));
console.log('contests:', data.CONTEST_DATA.length);
