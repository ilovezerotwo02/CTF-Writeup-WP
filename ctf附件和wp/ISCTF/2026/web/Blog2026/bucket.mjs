import { req, login } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

async function status(path, opts = {}) {
  const r = await req(path, { sid, ...opts });
  const code = (r.text.match(/<Code>([^<]+)<\/Code>/) || [, ''])[1];
  return { s: r.status, code, len: r.text.length, text: r.text };
}

console.log('=== bucket name fuzz (does bucket exist?) ===');
const names = [
  'blog-assets-1250000000', 'blog-assets', 'blog-public-1250000000', 'public-1250000000',
  'blog-1250000000', 'assets-1250000000', 'static-1250000000', 'blog2026-1250000000',
  'blog-images-1250000000', 'blog-backup-1250000000', 'isctf-1250000000', 'blog-assets-1250000001',
  'blog-assets-1300000000', 'blog', 'assets', 'static', 'public', 'upload', 'uploads',
  'flag-1250000000', 'secret-1250000000', 'blog-assets-private-1250000000',
];
for (const n of names) {
  const r = await status('/cos/' + n + '/probe.txt');
  console.log(n.padEnd(34), '|', r.s, '|', r.code.padEnd(14), '|', r.text.replace(/\s+/g, ' ').slice(0, 150));
}

console.log('\n=== methods on /cos path ===');
for (const m of ['GET', 'HEAD', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH']) {
  const r = await req('/cos/blog-assets-1250000000/flag-part2.txt', { sid, method: m, body: m === 'PUT' || m === 'POST' ? 'x' : undefined });
  console.log(m.padEnd(8), '|', r.status, '|', r.text.replace(/\s+/g, ' ').slice(0, 160));
}
