// probe50: 扫描 32040..32100 找同款应用实例（碎碎念 · 2026 / app.js 18160）
const HOST = '110.42.47.164';
const PORTS = [];
for (let p = 32040; p <= 32100; p++) PORTS.push(p);

const TIMEOUT = 4000;

async function get(port, path, opts = {}) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), TIMEOUT);
  try {
    const r = await fetch(`http://${HOST}:${port}${path}`, {
      signal: ctrl.signal,
      redirect: 'manual',
      ...opts,
    });
    const text = await r.text();
    return { status: r.status, text, headers: r.headers };
  } catch (e) {
    return { status: 0, err: e.cause?.code || e.name || String(e), text: '' };
  } finally {
    clearTimeout(t);
  }
}

const hits = [];
let idx = 0;
async function worker() {
  while (idx < PORTS.length) {
    const port = PORTS[idx++];
    const r = await get(port, '/');
    if (r.status === 200) {
      const title = (r.text.match(/<title>([^<]*)<\/title>/) || [])[1] || '';
      const app = await get(port, '/app.js');
      const cos = await get(port, '/cos/blog-assets-1250000000/flag-part2.txt');
      const line = `${port}\tlen=${r.text.length}\ttitle=${title}\tappjs=${app.status}/${app.text.length}\tcos=${cos.status}/${cos.text.length}`;
      hits.push(line);
      console.log(line);
      if (/碎碎念/.test(title) || app.text.length === 18160 || /AccessDenied/.test(cos.text)) {
        console.log('  >>> CANDIDATE', port, 'cosBody=', JSON.stringify(cos.text.slice(0, 200)));
      }
    } else if (r.status !== 0) {
      console.log(`${port}\tstatus=${r.status}\tlen=${r.text.length}`);
    }
  }
}
await Promise.all(Array.from({ length: 12 }, worker));
console.log('--- 200 端口总数', hits.length);
