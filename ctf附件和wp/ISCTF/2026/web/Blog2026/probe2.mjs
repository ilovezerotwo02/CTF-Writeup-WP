import { req, login, register, posts, me } from './cli.mjs';

function rnd() { return 'u' + Math.floor(Math.random() * 1e9); }

// 1) role injection at register -> login -> me
for (const extra of [{}, { role: 'admin' }, { role: 1 }, { is_admin: true }, { role: ['admin'] }]) {
  const u = rnd();
  const reg = await register(u, 'p', extra);
  const lg = await login(u, 'p');
  const m = lg.sid ? await me(lg.sid) : { status: -1, text: 'no sid' };
  console.log('extra=' + JSON.stringify(extra), '| reg', reg.status, reg.text, '| login sid', lg.sid, '| me', m.status, m.text);
}

// 2) login as 'admin' created earlier
const lg = await login('admin', 'p');
console.log('login admin:', lg.status, lg.text, 'sid', lg.sid);
if (lg.sid) console.log('  me:', (await me(lg.sid)).text);

// 3) session weirdness
for (const s of ['', 'admin', '1', '0'*32, 'f'.repeat(32), 'null', '../../etc/passwd']) {
  const r = await req('/api/me', { sid: s });
  console.log('sid[' + s + ']', r.status, r.text);
}
