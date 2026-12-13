// 完整还原：沙箱里跑出可用解码器，再把「对象属性参数」与「字面量参数」两类调用全部替换
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const raw = fs.readFileSync(path.join(__dirname, '_app.js'), 'utf8').replace(/^\uFEFF/, '');

// ---------- 1. 沙箱执行，拿到真实解码器 ----------
const stubEl = () => new Proxy({}, {
  get: (t, p) => (p === 'addEventListener' ? () => {} : (p === 'submit' ? () => {} : (typeof p === 'string' ? '' : undefined))),
  set: () => true,
});
const ctx = {
  console,
  document: { getElementById: stubEl, querySelector: stubEl, createElement: stubEl, body: stubEl },
  window: { addEventListener() {}, location: { hash: '' } },
  location: { hash: '', href: 'http://x/', replace() {} },
  history: { pushState() {}, replaceState() {} },
  fetch: () => Promise.resolve({ status: 200, text: () => Promise.resolve('{}') }),
  btoa: (s) => Buffer.from(String(s), 'binary').toString('base64'),
  atob: (s) => Buffer.from(String(s), 'base64').toString('binary'),
  FormData: class { get() { return ''; } },
  setTimeout, clearTimeout,
};
ctx.globalThis = ctx;
vm.createContext(ctx);
try { vm.runInContext(raw, ctx); } catch (e) { /* DOM 桩导致运行期报错，不影响解码器 */ }
const dec = ctx.a0_0x5c43;
if (typeof dec !== 'function') throw new Error('no decoder');

// ---------- 2. 收集 var NAME={_0xk:0xNN,...} 映射 ----------
const objMap = {}; // "NAME._0xk" -> number
const objRe = /var\s+([A-Za-z_$][\w$]*)\s*=\s*\{((?:_0x[0-9a-f]+\s*:\s*0x[0-9a-f]+\s*,?\s*)+)\}/gi;
let om;
while ((om = objRe.exec(raw))) {
  const name = om[1];
  const body = om[2];
  const pairRe = /(_0x[0-9a-f]+)\s*:\s*(0x[0-9a-f]+)/gi;
  let pm;
  while ((pm = pairRe.exec(body))) objMap[name + '.' + pm[1]] = parseInt(pm[2], 16);
}
console.log('obj entries:', Object.keys(objMap).length);

// ---------- 3. 文本替换 ----------
let src = raw;

// 3a. NAME._0xk -> 解码后的字符串
let replacedProps = 0;
src = src.replace(/\b([A-Za-z_$][\w$]*)\.(_0x[0-9a-f]+)\b/gi, (full, name, prop) => {
  const v = objMap[name + '.' + prop];
  if (v === undefined) return full;
  const s = dec(v);
  if (s === undefined) return full;
  replacedProps++;
  return JSON.stringify(s);
});
console.log('props replaced:', replacedProps);

// 3b. _0xfn(0xNN) -> 解码后的字符串
const cache = {};
let replacedCalls = 0;
src = src.replace(/_0x[0-9a-f]+\(\s*(0x[0-9a-f]+)\s*\)/gi, (full, num) => {
  const v = parseInt(num, 16);
  let s = cache[v];
  if (s === undefined) { try { s = dec(v); } catch (e) { s = undefined; } cache[v] = s; }
  if (typeof s !== 'string') return full;
  replacedCalls++;
  return JSON.stringify(s);
});
console.log('calls replaced:', replacedCalls, 'cache size:', Object.keys(cache).length);

fs.writeFileSync(path.join(__dirname, '_strings.json'), JSON.stringify(cache, null, 1), 'utf8');
fs.writeFileSync(path.join(__dirname, '_app_full.js'), src, 'utf8');
console.log('written _app_full.js', src.length);

// ---------- 4. 只打印 strict IIFE 部分 ----------
const i = src.indexOf("'use strict'");
const body = src.slice(i, src.indexOf('function a0_0x5f17', i) > 0 ? src.indexOf('function a0_0x5f17', i) : src.length);
fs.writeFileSync(path.join(__dirname, '_main.js'), body, 'utf8');
console.log('main size:', body.length);
