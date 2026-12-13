import net from 'node:net';

const HOST = '110.42.47.164';

function probe(port, payload, timeout = 4000) {
  return new Promise((resolve) => {
    const chunks = [];
    const s = new net.Socket();
    let done = false;
    const fin = (tag) => {
      if (done) return; done = true;
      try { s.destroy(); } catch {}
      resolve({ port, tag, data: Buffer.concat(chunks).toString('latin1').slice(0, 600) });
    };
    s.setTimeout(timeout);
    s.on('timeout', () => fin('timeout'));
    s.on('error', (e) => { if (!chunks.length) { done = true; resolve({ port, tag: 'error:' + e.code, data: '' }); } });
    s.on('data', (d) => { chunks.push(d); if (chunks.length >= 3) fin('data'); });
    s.on('close', () => fin('close'));
    s.connect(port, HOST, () => {
      if (payload) s.write(payload);
      setTimeout(() => fin('idle'), timeout - 500);
    });
  });
}

const targets = [
  [2375, 'GET /version HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n'],
  [2376, 'GET /version HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n'],
  [6379, 'INFO server\r\n'],
  [3306, ''],
  [5432, ''],
  [27017, ''],
  [9000, 'GET /minio/health/live HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [9200, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [11211, 'version\r\n'],
  [5984, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [8500, 'GET /v1/status/leader HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [3000, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [8080, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [8888, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [5000, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [8000, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [9090, 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'],
  [22, ''],
  [21, ''],
];

for (const [p, payload] of targets) {
  const r = await probe(p, payload, 3500);
  const flat = r.data.replace(/\r?\n/g, ' | ').slice(0, 220);
  console.log(`${String(p).padEnd(6)} ${r.tag.padEnd(14)} ${flat || '(empty)'}`);
}
