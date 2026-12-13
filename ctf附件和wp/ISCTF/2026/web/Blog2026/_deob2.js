// 纯 JS 实现解码器（不执行混淆代码），并暴力破解数组轮转偏移
const fs = require('fs');
const path = require('path');

const src = fs.readFileSync(path.join(__dirname, '_app.js'), 'utf8').replace(/^\uFEFF/, '');

// 1) 取出字符串数组字面量
const s17 = src.indexOf('function a0_0x5f17');
const arrStart = src.indexOf('[', s17);
// 找到匹配的 ]
let depth = 0, arrEnd = -1, inS = false;
for (let i = arrStart; i < src.length; i++) {
  const c = src[i];
  if (inS) { if (c === "'" || c === '"') inS = false; continue; }
  if (c === "'" || c === '"') { inS = true; continue; }
  if (c === '[') depth++;
  else if (c === ']') { depth--; if (depth === 0) { arrEnd = i; break; } }
}
const raw = src.slice(arrStart, arrEnd + 1);
const ARR = JSON.parse(raw.replace(/'/g, '"'));
console.log('array len =', ARR.length);

// 2) 自定义 base64（a-z A-Z 0-9 + /）
const ALPH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/';
const IDX = {};
for (let i = 0; i < ALPH.length; i++) IDX[ALPH[i]] = i;

const B64STD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function b64decodeCustom(str) {
  // 把自定义字母表映射回标准 base64
  let std = '';
  for (const c of str) {
    if (c === '=') { std += '='; continue; }
    const v = IDX[c];
    if (v === undefined) return null;
    std += B64STD[v];
  }
  try { return Buffer.from(std, 'base64').toString('binary'); } catch (e) { return null; }
}
// 还原出 UTF-8 字符串
function toUtf8(bin) {
  try { return Buffer.from(bin, 'binary').toString('utf8'); } catch (e) { return null; }
}

function decodeAt(arr, rot, arg) {
  const idx = arg - 207;
  const s = arr[(idx + rot) % arr.length];
  const bin = b64decodeCustom(s);
  if (bin === null) return null;
  return toUtf8(bin);
}

// 3) 暴力破解 rot：让所有调用点都能解出「像 JS 代码」的字符串
const calls = new Set();
const re = /_0x[0-9a-f]+\(\s*(0x[0-9a-f]+)\s*\)/gi;
let m;
while ((m = re.exec(src))) calls.add(parseInt(m[1], 16));
const keys = [...calls];
console.log('distinct keys =', keys.length, 'range', Math.min(...keys), Math.max(...keys));

let best = null;
for (let rot = 0; rot < ARR.length; rot++) {
  let ok = 0, sample = [];
  for (const k of keys) {
    const s = decodeAt(ARR, rot, k);
    if (s && /^[\x20-\x7e\u4e00-\u9fff]{1,80}$/.test(s)) { ok++; }
    if (sample.length < 3) sample.push(s);
  }
  const score = ok / keys.length;
  if (!best || score > best.score) best = { rot, score, sample };
  if (score === 1) { best = { rot, score, sample }; break; }
}
console.log('best', best.rot, 'score', best.score, best.sample);

const table = {};
for (const k of keys) table['0x' + k.toString(16)] = decodeAt(ARR, best.rot, k);
fs.writeFileSync(path.join(__dirname, '_strings.json'), JSON.stringify(table, null, 1), 'utf8');

let out = src.replace(/_0x([0-9a-f]+)\(\s*(0x[0-9a-f]+)\s*\)/gi, (full, fn, num) => {
  const k = parseInt(num, 16);
  const s = decodeAt(ARR, best.rot, k);
  if (s === null || s === undefined) return full;
  return JSON.stringify(s);
});
fs.writeFileSync(path.join(__dirname, '_app_deob.js'), out, 'utf8');
console.log('written _app_deob.js', out.length);
