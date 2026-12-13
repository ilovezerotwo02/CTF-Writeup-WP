import { login, register, me, req } from './cli.mjs';

console.log('=== existence check: register 站主 etc (409 = exists) ===');
for (const n of ['站主', 'admin', 'administrator', 'root']) {
  const r = await register(n, 'testpwd');
  console.log('REG', JSON.stringify(n), '->', r.status, r.text);
}

console.log('\n=== username charset acceptance ===');
const chars = ['a b', 'a-b', 'a_b', "a'b", 'a"b', 'a;b', 'a/b', 'admin ', ' admin', 'ADMIN', 'Admin', "a'or'1'='1", '<script>', 'aB9', '😀', '站主2', 'a.b', 'a@b', 'a+b'];
for (const c of chars) {
  const r = await register(c, 'p');
  console.log(JSON.stringify(c).padEnd(16), '->', r.status, r.text.slice(0, 100));
}

console.log('\n=== login SQLi probes ===');
const sqlis = ["' OR 1=1-- -", "' OR '1'='1", "admin'-- -", "admin' OR '1'='1'-- -", "' OR 1=1 LIMIT 1-- -", "\\", "admin'#", '" OR 1=1-- -'];
for (const s of sqlis) {
  const r = await login(s, 'x');
  console.log(JSON.stringify(s).padEnd(26), '->', r.status, r.text.slice(0, 120));
}

console.log('\n=== login with password SQLi on known user ===');
for (const p of ["' OR '1'='1", "x' OR '1'='1", "' OR 1=1-- -"]) {
  const r = await login('u6677', p);
  console.log(JSON.stringify(p).padEnd(20), '->', r.status, r.text.slice(0, 120));
}

console.log('\n=== login missing fields / types ===');
for (const body of [{}, { username: 'u6677' }, { password: 'Passw0rd!' }, { username: null, password: null }, { username: 123, password: 456 }, { username: { a: 1 }, password: 'p' }, { username: ['u6677'], password: ['Passw0rd!'] }]) {
  const r = await req('/api/login', { method: 'POST', body });
  console.log(JSON.stringify(body).padEnd(50), '->', r.status, r.text.slice(0, 120));
}
