// probe62: sid 结构分析
// 假设 A: sid 是纯随机 32hex 查表     -> 字节均匀、与用户名无关、长度恒定
// 假设 B: sid = AES/DES ECB/HMAC(用户名+随机) -> 可能随用户名变化、可能有块结构
// 假设 C: sid = base64/hex of 加密的 session blob -> 长度可能随用户名变化
const HOST = '110.42.47.164';
const PORT = process.argv[2] || 32042;

const post = async (path, body, cookie) => {
  const h = { 'content-type': 'application/json' };
  if (cookie) h.cookie = cookie;
  const r = await fetch(`http://${HOST}:${PORT}${path}`, { method: 'POST', headers: h, body: JSON.stringify(body) });
  const t = await r.text();
  const sc = r.headers.getSetCookie ? r.headers.getSetCookie() : [];
  const m = sc.join(';').match(/sid=([0-9a-fA-F]+)/);
  return { status: r.status, text: t, sid: m ? m[1] : null };
};

const hexToBuf = (h) => Buffer.from(h, 'hex');
const entropy = (buf) => {
  const freq = new Array(256).fill(0);
  for (const b of buf) freq[b]++;
  let e = 0;
  for (const f of freq) { if (f) { const p = f / buf.length; e -= p * Math.log2(p); } }
  return e;
};

(async () => {
  const stamp = Date.now().toString(36);
  console.log(`target ${HOST}:${PORT}\n`);

  // 1) 不同长度用户名 -> sid 长度/块数是否变化
  console.log('=== 1) 用户名长度 vs sid');
  for (const len of [3, 5, 8, 12, 16, 20]) {
    const u = ('u' + stamp).slice(0, Math.max(3, len)).padEnd(len, 'a').slice(0, 20);
    const r = await post('/api/register', { username: u, password: 'Passw0rd!' });
    const b = r.sid ? hexToBuf(r.sid) : null;
    console.log(`  len=${String(len).padEnd(2)} user=${u.padEnd(21)} status=${r.status} sidLen=${r.sid ? r.sid.length : 0} bytes=${b ? b.length : 0} ent=${b ? entropy(b).toFixed(2) : '-'} sid=${r.sid}`);
  }

  // 2) 同一用户多次登录 -> sid 是否可预测/重复
  console.log('\n=== 2) 同一用户 8 次登录');
  const u2 = 'c' + stamp;
  await post('/api/register', { username: u2, password: 'Passw0rd!' });
  const sids = [];
  for (let i = 0; i < 8; i++) {
    const r = await post('/api/login', { username: u2, password: 'Passw0rd!' });
    sids.push(r.sid);
    console.log(`  #${i} ${r.sid}`);
  }
  // 检查重复 / 前缀共享
  const uniq = new Set(sids);
  console.log(`  unique=${uniq.size}/8  dup=${sids.length - uniq.size}`);
  // 逐字节位置统计（是否某些位置固定）
  const bufs = sids.filter(Boolean).map(hexToBuf);
  if (bufs.length) {
    const fixed = [];
    for (let i = 0; i < bufs[0].length; i++) {
      const vals = new Set(bufs.map((b) => b[i]));
      if (vals.size === 1) fixed.push(`${i}=${[...vals][0].toString(16).padStart(2, '0')}`);
    }
    console.log(`  固定字节位置: ${fixed.length ? fixed.join(' ') : '无（所有位置都在变）'}`);
    // 全字节熵（所有 sid 拼接）
    const all = Buffer.concat(bufs);
    console.log(`  拼接熵=${entropy(all).toFixed(3)} bit/byte (理想 8.00)`);
  }

  // 3) 同用户名、不同密码 -> 是否仍是随机
  console.log('\n=== 3) 同用户名不同密码（新注册）');
  for (const pw of ['a', 'bb', 'ccc']) {
    const u = 'p' + pw + stamp;
    const r = await post('/api/register', { username: u, password: pw + 'Passw0rd!' });
    console.log(`  pw=${(pw + 'Passw0rd!').padEnd(12)} status=${r.status} sid=${r.sid}`);
  }

  // 4) hex 是否包含可打印 ASCII（若是明文 hex 编码的 session）
  console.log('\n=== 4) sid 解码后可打印性');
  for (const s of sids.filter(Boolean).slice(0, 4)) {
    const b = hexToBuf(s);
    const printable = [...b].filter((x) => x >= 0x20 && x < 0x7f).length;
    console.log(`  ${s} -> ascii="${b.toString('latin1').replace(/[^\x20-\x7e]/g, '.')}" printable=${printable}/16`);
  }

  // 5) base64 解码尝试（若是 base64 而非 hex）
  console.log('\n=== 5) 是否可能是 base64url 被当作 hex');
  const s0 = sids[0];
  if (s0) {
    for (const enc of ['base64', 'base64url']) {
      try {
        const b = Buffer.from(s0, enc);
        console.log(`  ${enc} -> ${b.length} bytes ${b.toString('hex')}`);
      } catch (e) { console.log(`  ${enc} failed`); }
    }
  }
})();
