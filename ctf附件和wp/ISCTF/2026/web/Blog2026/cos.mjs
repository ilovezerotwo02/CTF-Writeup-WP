import { req, login } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

const paths = [
  '/cos/blog-assets-1250000000/flag-part2.txt',
  '/cos/blog-assets-1250000000/',
  '/cos/',
  '/cos',
  '/cos/blog-assets-1250000000',
  '/cos/blog-assets-1250000000/flag-part1.txt',
  '/cos/blog-assets-1250000000/flag.txt',
];
for (const p of paths) {
  const r = await req(p, { sid });
  console.log('===', p, '->', r.status);
  console.log(r.text.slice(0, 500));
  console.log('hdrs:', JSON.stringify(r.headers));
}
