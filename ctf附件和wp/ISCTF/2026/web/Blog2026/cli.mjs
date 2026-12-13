// Blog2026 交互客户端
const BASE = process.env.BASE || 'http://110.42.47.164:32073';

export { BASE };

export function b64(s) {
  return Buffer.from(String(s), 'utf8').toString('base64');
}

export async function req(path, opts = {}) {
  const headers = Object.assign({}, opts.headers);
  if (opts.sid) headers['Cookie'] = 'sid=' + opts.sid;
  if (opts.body && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
  const r = await fetch(BASE + path, {
    method: opts.method || 'GET',
    headers,
    body: opts.body ? (typeof opts.body === 'string' ? opts.body : JSON.stringify(opts.body)) : undefined,
    redirect: 'manual',
  });
  const text = await r.text();
  let json = null;
  try { json = JSON.parse(text); } catch {}
  return { status: r.status, text, json, headers: Object.fromEntries(r.headers) };
}

export async function login(username, password) {
  const r = await req('/api/login', { method: 'POST', body: { username, password } });
  const sc = r.headers['set-cookie'] || '';
  const m = sc.match(/sid=([0-9a-f]+)/);
  return { ...r, sid: m ? m[1] : null };
}

export async function register(username, password, extra = {}) {
  const r = await req('/api/register', { method: 'POST', body: { username, password, ...extra } });
  const sc = r.headers['set-cookie'] || '';
  const m = sc.match(/sid=([0-9a-f]+)/);
  return { ...r, sid: m ? m[1] : null };
}

export async function posts(sid, pageId) {
  return req('/api/posts?page_id=' + encodeURIComponent(pageId), { sid });
}

export async function me(sid) {
  return req('/api/me', { sid });
}

if (process.argv[1] && process.argv[1].endsWith('cli.mjs')) {
  const [cmd, ...rest] = process.argv.slice(2);
  if (cmd === 'login') {
    const r = await login(rest[0], rest[1]);
    console.log(r.status, r.text, 'sid=' + r.sid);
  } else if (cmd === 'posts') {
    const r = await posts(rest[0], rest[1]);
    console.log(r.status, r.text);
  } else if (cmd === 'me') {
    const r = await me(rest[0]);
    console.log(r.status, r.text);
  }
}
