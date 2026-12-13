import { req, login } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

console.log('=== login with extra fields ===');
const combos = [
  { username: 'u6677', password: 'Passw0rd!', role: 'admin' },
  { username: 'u6677', password: 'Passw0rd!', user: { role: 'admin' } },
  { username: 'u6677', password: 'Passw0rd!', admin: true },
  { username: 'u6677', password: 'Passw0rd!', isAdmin: true },
  { username: 'u6677', password: 'Passw0rd!', is_admin: 1 },
];
for (const b of combos) {
  const r = await req('/api/login', { method: 'POST', body: b });
  const s = (r.headers['set-cookie'] || '').match(/sid=([0-9a-f]+)/);
  const m = s ? await req('/api/me', { sid: s[1] }) : { text: 'no sid' };
  console.log(JSON.stringify(b), '->', r.status, r.text, '| me:', m.text);
}

console.log('\n=== register with form-encoded / multipart ===');
const form = 'username=u_form1&password=p&role=admin';
let r = await req('/api/register', { method: 'POST', body: form, headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
console.log('form-urlencoded ->', r.status, r.text);

console.log('\n=== does /api/me reflect session obj keys? try setting via register then login ===');
// check json body with nested
r = await req('/api/register', { method: 'POST', body: { username: 'u_nest', password: 'p', profile: { role: 'admin' }, roles: ['admin'], permissions: ['admin'] } });
console.log('nested reg ->', r.status, r.text);
const lg = await login('u_nest', 'p');
console.log('me ->', (await req('/api/me', { sid: lg.sid })).text);
