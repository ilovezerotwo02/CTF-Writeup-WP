import { req, b64 } from './cli.mjs';

const u = await req('/api/login', { method: 'POST', body: { username: 'u6677', password: 'Passw0rd!' } });
const sid = (u.headers['set-cookie'] || '').match(/sid=([0-9a-f]+)/)?.[1];
if (!sid) { console.log('login failed', u.status, u.text); process.exit(1); }

// ---------- backend fingerprint via unicode digits ----------
console.log('=== int() fingerprint (python?) ===');
const cases = [
  ['ascii 10', '10'],
  ['underscore 1_0', '1_0'],
  ['arabic-indic ١٠', '\u0661\u0660'],
  ['fullwidth １０', '\uFF11\uFF10'],
  ['devanagari १०', '\u0967\u0966'],
  ['plus 10', '+10'],
];
for (const [n, s] of cases) {
  const r = await req('/api/posts?page_id=' + encodeURIComponent(b64(s)), { sid });
  console.log('  ', n.padEnd(18), r.status, r.text.replace(/\s+/g, ' ').slice(0, 120));
}

// ---------- path fuzz: 401/405 signatures reveal existing routes ----------
console.log('\n=== path fuzz (only non-404 shown) ===');
const words = `me login register logout posts post blog admin admins administrator user users account accounts profile setting settings config
flag flags secret secrets key keys token tokens session sessions auth oauth sso role roles permission permissions grant
cos bucket buckets object objects asset assets file files upload uploads download downloads static public private media
api v1 v2 v3 debug test dev internal manage management panel dashboard console shell exec run query sql db database
backup backups export import dump restore log logs audit history status health ping version info meta metrics
source src code app application server main index home note notes comment comments message messages mail email
report submit create new add edit update delete remove modify change reset password passwd pwd signup signin
gallery image images img photo photos album tag tags category search find list all get set put`
  .split(/\s+/).filter(Boolean);

const paths = new Set();
for (const w of words) {
  paths.add('/' + w);
  paths.add('/api/' + w);
  paths.add('/api/' + w + '/');
  for (const w2 of ['admin', 'list', 'all', 'me', 'flag', 'read', 'view', 'get', 'info', 'role']) {
    paths.add('/api/' + w + '/' + w2);
  }
}

const hits = [];
for (const p of paths) {
  const r = await req(p, { sid });
  if (r.status !== 404) hits.push({ p, s: r.status, t: r.text.replace(/\s+/g, ' ').slice(0, 140) });
}
for (const h of hits) console.log('  ', String(h.s).padEnd(4), h.p.padEnd(40), h.t);
console.log('total tested', paths.size, 'hits', hits.length);
