import { req, login, posts, me, b64 } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

console.log('=== numeric edge cases ===');
for (const n of ['0', '-0', '+1', '1e0', '16777217', '2147483648', '4294967296', '9223372036854775807', '9223372036854775808', '18446744073709551616', '1601', '1700', '2000', '5000', '10000']) {
  const r = await posts(sid, b64(n));
  console.log(n, '->', r.status, r.text.slice(0, 100));
}

console.log('\n=== extra query params on /api/posts ===');
const extras = ['&debug=1', '&limit=1000', '&order=id', '&author=admin', '&id=1', '&page=1', '&fields=*', '&format=json', '&callback=x', '&raw=1', '&all=1', '&admin=1'];
for (const e of extras) {
  const r = await req('/api/posts?page_id=MQ==' + e, { sid });
  console.log(e, '->', r.status, r.text.slice(0, 150));
}

console.log('\n=== missing / array page_id ===');
for (const q of ['', '?page_id=', '?page_id[]=MQ==', '?page_id[a]=MQ==', '?PAGE_ID=MQ==', '?page_id=MQ==&page_id=Mg==']) {
  const r = await req('/api/posts' + q, { sid });
  console.log(JSON.stringify(q), '->', r.status, r.text.slice(0, 150));
}

console.log('\n=== other methods on /api/me ===');
for (const m of ['POST', 'PUT', 'PATCH', 'DELETE']) {
  const r = await req('/api/me', { sid, method: m, body: { role: 'admin' } });
  console.log(m, '->', r.status, r.text.slice(0, 120));
}

console.log('\n=== register/login fuzz ===');
for (const p of ['/api/register', '/api/login', '/api/logout']) {
  const r = await req(p, { method: 'GET', sid });
  console.log('GET', p, '->', r.status, r.text.slice(0, 120));
}
