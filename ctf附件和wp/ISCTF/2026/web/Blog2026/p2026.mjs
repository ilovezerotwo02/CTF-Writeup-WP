import { req, login, posts, b64 } from './cli.mjs';

// page 2026 full content
const u = await login('u6677', 'Passw0rd!');
const sid = u.sid;
const r = await posts(sid, b64(2026));
console.log('=== page 2026 raw JSON ===');
console.log(r.text);
console.log('\n=== hexdump of content ===');
const j = r.json;
console.log(JSON.stringify(j.content));
