const fs = require('fs');
const vm = require('vm');
const path = require('path');

const f = path.join(__dirname, '_app.js');
let src = fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '');

const i5c43 = src.indexOf('function a0_0x5c43');
const i5f17 = src.indexOf('function a0_0x5f17');
const strictIdx = src.lastIndexOf("(function(){'use strict'");

let pre = src.slice(i5c43, strictIdx).replace(/,\s*$/, '');
const f17 = src.slice(i5f17);           // 到文件末尾（含 return 语句）
const prelude = pre + ';\n' + f17;

const ctx = { console };
vm.createContext(ctx);
vm.runInContext(prelude, ctx);

const dec = ctx.a0_0x5c43;
console.log('sample:', JSON.stringify([dec(0xec), dec(0x107), dec(0xf0)]));

const calls = new Set();
const re = /_0x[0-9a-f]+\(\s*(0x[0-9a-f]+)\s*\)/gi;
let m, n = 0;
while ((m = re.exec(src))) { calls.add(parseInt(m[1], 16)); n++; }
console.log('call sites:', n, 'distinct:', calls.size);

const table = {};
for (const v of calls) {
  try { table['0x' + v.toString(16)] = dec(v); } catch (e) { table['0x' + v.toString(16)] = '<ERR>'; }
}
fs.writeFileSync(path.join(__dirname, '_strings.json'), JSON.stringify(table, null, 1), 'utf8');

let out = src.replace(/_0x([0-9a-f]+)\(\s*(0x[0-9a-f]+)\s*\)/gi, (full, fn, num) => {
  const v = parseInt(num, 16);
  const s = table['0x' + v.toString(16)];
  if (s === undefined || s === '<ERR>') return full;
  return JSON.stringify(s);
});
fs.writeFileSync(path.join(__dirname, '_app_deob.js'), out, 'utf8');
console.log('out size:', out.length);
