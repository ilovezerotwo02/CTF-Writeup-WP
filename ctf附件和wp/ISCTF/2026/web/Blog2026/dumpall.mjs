import { login, posts, b64 } from './cli.mjs';
import fs from 'fs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

const rows = [];
for (let i = 1; i <= 2026; i++) {
  const r = await posts(sid, b64(i));
  if (r.status === 200 && r.json) rows.push({ id: i, ...r.json });
}
console.log('fetched', rows.length);
fs.writeFileSync('_all_posts.json', JSON.stringify(rows, null, 1));

const authors = {};
for (const r of rows) authors[r.author] = (authors[r.author] || 0) + 1;
console.log('authors', authors);

// unique contents
const uniq = new Set(rows.map((r) => r.content));
console.log('unique content count', uniq.size);

// interesting: content longer than 40 chars, or containing ascii keywords
const kw = /flag|ISCTF|secret|admin|pass|token|key|cos|bucket|http|owner|站主/i;
console.log('\n=== interesting rows ===');
for (const r of rows) {
  if (kw.test(r.content) || r.content.length > 40) {
    console.log(r.id, '|', r.author, '|', r.at, '|', JSON.stringify(r.content));
  }
}
