import { req, login, posts, me, b64 } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;
console.log('sid', sid, 'me', (await me(sid)).text);

const paths = ['/api/flag','/flag','/admin','/api/admin','/api/users','/api/user','/api/config','/api/posts/1','/api/secret','/source','/app.py','/main.py','/.git/config','/console','/debug','/api/debug','/api/status','/health','/api/health','/api/version','/api/upload','/upload','/server','/server.py','/bot','/api/report','/report','/api/comments','/comments','/api/search','/search','/api/note','/api/notes','/api/flag.txt','/flag.txt','/Dockerfile','/docker-compose.yml','/requirements.txt','/package.json','/api/auth','/api/session','/api/sessions','/api/role','/api/whoami','/api/me/role','/api/profile','/api/account','/api/settings','/api/pages','/api/page','/api/all','/api/list','/api/db','/api/sql','/api/query','/api/exec','/api/eval','/api/render','/api/template','/api/import','/api/export','/api/backup'];
for (const p of paths) {
  try {
    const r = await req(p, { sid });
    if (r.status !== 404) console.log(p, '->', r.status, r.text.slice(0, 300).replace(/\n/g, ' '));
  } catch (e) { console.log(p, 'ERR', e.message); }
}
console.log('--- done paths ---');
