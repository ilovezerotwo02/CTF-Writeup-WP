// 用关键词白名单给每个轮转偏移打分，选出正确偏移
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.join(__dirname, '_app.js'), 'utf8').replace(/^\uFEFF/, '');

const s17 = src.indexOf('function a0_0x5f17');
const arrStart = src.indexOf('[', s17);
let depth = 0, arrEnd = -1, inS = false;
for (let i = arrStart; i < src.length; i++) {
  const c = src[i];
  if (inS) { if (c === "'" || c === '"') inS = false; continue; }
  if (c === "'" || c === '"') { inS = true; continue; }
  if (c === '[') depth++;
  else if (c === ']') { depth--; if (depth === 0) { arrEnd = i; break; } }
}
const ARR = JSON.parse(src.slice(arrStart, arrEnd + 1).replace(/'/g, '"'));

const ALPH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/';
const IDX = {}; for (let i = 0; i < ALPH.length; i++) IDX[ALPH[i]] = i;
const B64STD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';

function dec1(s) {
  let std = '';
  for (const c of s) {
    if (c === '=') { std += '='; continue; }
    const v = IDX[c]; if (v === undefined) return null;
    std += B64STD[v];
  }
  try { return Buffer.from(std, 'base64').toString('utf8'); } catch (e) { return null; }
}
const TABLE = ARR.map(dec1);

const KW = ['fetch', 'POST', 'GET', 'replace', 'addEventListener', 'JSON', 'parse', 'stringify',
  'toString', 'textContent', 'querySelector', 'loginForm', 'registerForm', 'username', 'password',
  'status', 'data', 'body', 'method', 'same-origin', 'credentials', 'btoa', 'atob', 'location',
  'hash', 'history', 'pushState', 'replaceState', 'decodeURIComponent', 'FormData', 'getElementById',
  'innerHTML', '/api', 'login', 'register', 'logout', 'page', 'id', 'title', 'content', 'redirect',
  'error', 'msg', 'token', 'flag', 'admin', 'preventDefault', 'then', 'catch', 'forEach', 'map',
  'Content-Type', 'application/json', 'split', 'slice', 'substring', 'Number', 'String'];

const calls = new Set();
const re = /_0x[0-9a-f]+\(\s*(0x[0-9a-f]+)\s*\)/gi;
let m; while ((m = re.exec(src))) calls.add(parseInt(m[1], 16));
const keys = [...calls];

const results = [];
for (let rot = 0; rot < ARR.length; rot++) {
  let hits = 0;
  for (const k of keys) {
    const idx = (k - 207 + rot) % ARR.length;
    const s = TABLE[idx];
    if (s && KW.includes(s)) hits++;
  }
  results.push([rot, hits]);
}
results.sort((a, b) => b[1] - a[1]);
console.log('top rotations:', results.slice(0, 5));
const bestRot = results[0][0];
console.log('chosen rot =', bestRot);

const table = {};
for (const k of keys) table['0x' + k.toString(16)] = TABLE[(k - 207 + bestRot) % ARR.length];
fs.writeFileSync(path.join(__dirname, '_strings.json'), JSON.stringify(table, null, 1), 'utf8');
console.log('mapping sample:', Object.entries(table).slice(0, 15));
