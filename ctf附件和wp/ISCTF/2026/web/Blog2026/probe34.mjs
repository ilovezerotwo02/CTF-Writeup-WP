import { req } from './cli.mjs';
import fs from 'node:fs';
import crypto from 'node:crypto';

// ---------- 1. 全部 unique 帖子正文（找隐藏线索/密码暗示） ----------
const all = JSON.parse(fs.readFileSync('_all_posts.json', 'utf8'));
const seen = new Map();
for (const p of all) if (!seen.has(p.content)) seen.set(p.content, p);
console.log('=== unique contents:', seen.size, '===');
let i = 0;
for (const [c, p] of seen) {
  console.log(`#${++i} id=${p.id} author=${p.author} at=${p.at}`);
  console.log('   ' + c.replace(/\n/g, '\n   '));
}

// ---------- 2. sid 可预测性 ----------
const J = b => ({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) });
const sids = [];
for (let k = 0; k < 12; k++) {
  const u = 'sc' + Date.now() % 100000 + k;
  const r = await req('/api/register', J({ username: u, password: 'pw' + k }));
  const s = (r.headers?.['set-cookie'] || '').match(/sid=([0-9a-f]+)/)?.[1];
  if (s) sids.push({ u, s });
  await new Promise(r2 => setTimeout(r2, 30));
}
console.log('\n=== collected sids ===');
sids.forEach(({ u, s }) => console.log(` ${u} -> ${s}`));

const md5 = s => crypto.createHash('md5').update(s).digest('hex');
const set = new Set(sids.map(x => x.s));

// chain check
console.log('\nchain md5(prev)==next ?', sids.some((x, i2) => i2 > 0 && md5(sids[i2 - 1].s) === x.s));

// brute small-int patterns
const pats = {
  'md5(n)': n => md5(String(n)),
  'md5(hex n)': n => md5(n.toString(16)),
  'md5(n+"\\n")': n => md5(n + '\n'),
};
let found = false;
for (const [name, f] of Object.entries(pats)) {
  for (let n = 0; n < 2000000; n++) {
    if (set.has(f(n))) { console.log(`HIT pattern ${name} n=${n}`); found = true; break; }
  }
  console.log(`  ${name}: ${found ? 'HIT' : 'no hit in 0..2e6'}`);
  if (found) break;
}

// username-based
for (const { u, s } of sids) {
  const cands = {
    'md5(user)': md5(u), 'md5(user:pass)': md5(u + ':pw' + sids.indexOf(sids.find(z => z.u === u))),
    'md5(user+user)': md5(u + u), 'sha256(user)[:32]': crypto.createHash('sha256').update(u).digest('hex').slice(0, 32),
  };
  for (const [k, v] of Object.entries(cands)) if (v === s) console.log(`HIT ${k} for ${u}`);
}
console.log('done sid analysis');
