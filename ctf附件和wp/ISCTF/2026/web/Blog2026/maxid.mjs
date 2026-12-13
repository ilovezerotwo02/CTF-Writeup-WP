import { login, posts, b64 } from './cli.mjs';

const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;

// find max existing id
let lo = 2000, hi = 200000;
const exists = async (n) => (await posts(sid, b64(n))).status === 200;
console.log('2000', await exists(2000), '2500', await exists(2500), '3000', await exists(3000), '4000', await exists(4000), '4999', await exists(4999));
if (await exists(2001)) {
  while (lo + 1 < hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (await exists(mid)) lo = mid; else hi = mid;
  }
  console.log('MAX EXISTING ID =', lo, 'next 404 =', hi);
}
