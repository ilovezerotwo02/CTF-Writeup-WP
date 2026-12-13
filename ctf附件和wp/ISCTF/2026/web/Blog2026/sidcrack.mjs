import crypto from 'crypto';
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');
const sids = ['23efcc8d98fd424205152643ad94e5a9', '850c7b6afe797d47b8cc43e71e603fdd', '4d7db7d97503fa412d8d9e81663be04c'];
const cands = [];
const user = 'u6677', pass = 'Passw0rd!';
for (const t of [
  user, pass, user + pass, pass + user, user + ':' + pass, user + '|' + pass,
  user + '@' + pass, 'u6677' + 'Passw0rd!', 'admin', 'admin:p', 'adminadmin',
  '2026', 'blog2026', 'Blog2026', 'ISCTF', 'isctf2026', 'secret',
]) cands.push([t, md5(t)]);
for (const [t, h] of cands) {
  const hit = sids.find((s) => s === h);
  if (hit) console.log('HIT', JSON.stringify(t), h);
}
console.log('sample md5s:', cands.slice(0, 4));
// time-based guesses: recent unix timestamps
const now = Math.floor(Date.now() / 1000);
let found = false;
for (let d = -86400 * 3; d <= 60; d += 1) {
  const t = now + d;
  for (const suffix of ['', ':u6677', 'u6677', ':admin']) {
    if (sids.includes(md5(String(t) + suffix))) { console.log('TIMEHIT', t, suffix); found = true; }
    if (sids.includes(md5(String(t * 1000) + suffix))) { console.log('TIMEHIT-ms', t, suffix); found = true; }
  }
}
console.log('time scan found =', found);
