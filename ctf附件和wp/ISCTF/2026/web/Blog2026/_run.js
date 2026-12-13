// 真实执行：给 document/window/fetch 打桩，跑完整 app.js，然后调用全局 a0_0x5c43 解码
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const src = fs.readFileSync(path.join(__dirname, '_app.js'), 'utf8').replace(/^\uFEFF/, '');

const stubEl = () => ({
  addEventListener() {}, removeEventListener() {},
  set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h || ''; },
  set textContent(v) { this._t = v; }, get textContent() { return this._t || ''; },
  set value(v) { this._v = v; }, get value() { return this._v || ''; },
  submit() {}, focus() {},
});

const ctx = {
  console,
  document: {
    getElementById: () => stubEl(),
    querySelector: () => stubEl(),
    createElement: () => stubEl(),
    body: stubEl(),
  },
  window: { addEventListener() {}, location: { hash: '', href: 'http://x/' } },
  location: { hash: '', href: 'http://x/', pathname: '/', replace() {} },
  history: { pushState() {}, replaceState() {} },
  fetch: () => Promise.resolve({ status: 200, text: () => Promise.resolve('{}') }),
  btoa: (s) => Buffer.from(String(s), 'binary').toString('base64'),
  atob: (s) => Buffer.from(String(s), 'base64').toString('binary'),
  FormData: class { constructor(f) { this.f = f; } get() { return ''; } },
  setTimeout, clearTimeout,
};
ctx.globalThis = ctx;
vm.createContext(ctx);
try { vm.runInContext(src, ctx); } catch (e) { console.log('runtime err (ok):', e.message); }

const dec = ctx.a0_0x5c43;
console.log('decoder type:', typeof dec);
console.log('probe:', JSON.stringify([dec(0xec), dec(0x107), dec(0xef), dec(0xd2)]));
