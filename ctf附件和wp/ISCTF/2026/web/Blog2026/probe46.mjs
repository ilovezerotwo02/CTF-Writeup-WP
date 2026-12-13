import http from 'node:http';

const HOST = '110.42.47.164';

function call(port, path, { method = 'GET', body = null, sid = null, headers = {} } = {}) {
  return new Promise((resolve) => {
    const h = { ...headers };
    if (body) { h['Content-Type'] = 'application/json'; h['Content-Length'] = Buffer.byteLength(body); }
    if (sid) h['Cookie'] = 'sid=' + sid;
    const r = http.request({ host: HOST, port, path, method, headers: h, timeout: 6000 }, (res) => {
      let d = '';
      res.setEncoding('utf8');
      res.on('data', (c) => (d += c));
      res.on('end', () => resolve({ status: res.statusCode, text: d, headers: res.headers }));
    });
    r.on('timeout', () => { r.destroy(); resolve({ status: 'to', text: '' }); });
    r.on('error', (e) => resolve({ status: 'err' + e.code, text: '' }));
    if (body) r.write(body);
    r.end();
  });
}

// 32074 = fresh instance (few prior registrations)
const P = 32074;
const tag = Date.now().toString(36);

const builtins = ['fs', 'os', 'path', 'net', 'tls', 'dns', 'url', 'util', 'vm', 'child_process',
  'cluster', 'crypto', 'http', 'https', 'zlib', 'stream', 'events', 'buffer', 'string_decoder',
  'readline', 'repl', 'tty', 'v8', 'worker_threads', 'perf_hooks', 'async_hooks', 'inspector',
  'module', 'process', 'assert', 'querystring', 'punycode', 'timers', 'domain', 'constants', 'sys',
  'require', 'eval', 'global', 'Function', 'Object', 'Array', 'String', 'Number', 'Boolean',
  'Symbol', 'JSON', 'console', 'Promise', 'Date', 'RegExp', 'Error', 'Map', 'Set', 'WeakMap',
  'proxy', 'reflect', 'intl', 'atob', 'btoa', 'fetch', 'setTimeout', 'setInterval', 'Buffer'];

console.log('=== node-builtin / JS-global username blocklist on fresh 32074 ===');
const results = { 400: [], 409: [], 200: [], other: [] };
for (const n of builtins) {
  const r = await call(P, '/api/register', { method: 'POST', body: JSON.stringify({ username: n, password: 'q' }) });
  const s = typeof r.status === 'number' ? r.status : 0;
  const k = results[s] ? s : 'other';
  results[k].push(n + (k === 'other' ? `(${r.status})` : ''));
}
for (const k of ['400', '409', '200', 'other']) {
  console.log(`  ${k}: ${results[k].join(', ') || '(none)'}`);
}

// broader blocklist sweep: short lowercase alpha names 2-4 chars to find pattern
console.log('\n=== short-name sweep (find blocklist shape) ===');
const shorts = ['aa', 'ab', 'abc', 'abcd', 'zz', 'zzz', 'q', 'qq', 'fs', 'os', 'io', 'db', 's3',
  'cdn', 'ssh', 'ftp', 'dns', 'tcp', 'udp', 'ip', 'id', 'me', 'api', 'app', 'web', 'www', 'css',
  'js', 'img', 'png', 'log', 'tmp', 'var', 'bin', 'etc', 'lib', 'usr', 'opt', 'dev', 'run', 'sys'];
const r2 = { 400: [], 409: [], 200: [], other: [] };
for (const n of shorts) {
  const r = await call(P, '/api/register', { method: 'POST', body: JSON.stringify({ username: n, password: 'q' }) });
  const s = typeof r.status === 'number' ? r.status : 0;
  const k = r2[s] ? s : 'other';
  r2[k].push(n);
}
for (const k of ['400', '409', '200', 'other']) {
  console.log(`  ${k}: ${r2[k].join(', ') || '(none)'}`);
}
