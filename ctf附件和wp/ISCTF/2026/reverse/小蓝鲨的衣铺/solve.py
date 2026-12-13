#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISCTF 2026 / reverse / 小蓝鲨的衣铺
恢复被下架的「遗物箱」(BS-RELIC-2077) 内容。

链路
----
CB2 载荷 RLE 解压 -> slot1 LZ77 变体 codec(字典=父记录) -> 全部 216 条内容
JNL2 事务日志 -> 每个 alias 真正 commit 的 mount
reader.exe --probe -> 每路径 6 条挂载准入记录
拼 ticket -> RVM3 执行机 -> K1 -> AES-256-GCM 解第一段
K2 = SHA256("BS2-CONTINUE"|00|K1|salt) -> 解第二段 -> flag

依赖：Python 标准库 + 同目录 reader.exe
"""
import sys, os, json, struct, zlib, hashlib, hmac, subprocess

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '小蓝鲨的衣铺')
if not os.path.isdir(ROOT):
    ROOT = HERE
FILES = {0: 'asset.ocas', 1: 'patch.ocas'}

# ======================= AES-256-GCM（纯标准库） =======================
SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16]
RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36,0x6c,0xd8,0xab,0x4d]

def _xtime(a):
    a <<= 1
    return (a ^ 0x11b) & 0xff if a & 0x100 else a & 0xff

def _gmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a = _xtime(a); b >>= 1
    return r

M2 = [_gmul(i, 2) for i in range(256)]
M3 = [_gmul(i, 3) for i in range(256)]

class AES:
    def __init__(self, key):
        self.nk = len(key) // 4
        self.nr = self.nk + 6
        w = [list(key[4*i:4*i+4]) for i in range(self.nk)]
        for i in range(self.nk, 4*(self.nr+1)):
            t = list(w[i-1])
            if i % self.nk == 0:
                t = [SBOX[b] for b in t[1:]+t[:1]]
                t[0] ^= RCON[i//self.nk-1]
            elif self.nk > 6 and i % self.nk == 4:
                t = [SBOX[b] for b in t]
            w.append([w[i-self.nk][j] ^ t[j] for j in range(4)])
        self.rk = w

    def encrypt_block(self, blk):
        s = [[blk[r+4*c] for c in range(4)] for r in range(4)]
        self._ark(s, 0)
        for rnd in range(1, self.nr+1):
            for r in range(4):
                for c in range(4):
                    s[r][c] = SBOX[s[r][c]]
            for r in range(1, 4):
                s[r] = s[r][r:] + s[r][:r]
            if rnd != self.nr:
                for c in range(4):
                    a = [s[r][c] for r in range(4)]
                    s[0][c] = M2[a[0]] ^ M3[a[1]] ^ a[2] ^ a[3]
                    s[1][c] = a[0] ^ M2[a[1]] ^ M3[a[2]] ^ a[3]
                    s[2][c] = a[0] ^ a[1] ^ M2[a[2]] ^ M3[a[3]]
                    s[3][c] = M3[a[0]] ^ a[1] ^ a[2] ^ M2[a[3]]
            self._ark(s, rnd)
        return bytes(s[r][c] for c in range(4) for r in range(4))

    def _ark(self, s, rnd):
        for c in range(4):
            for r in range(4):
                s[r][c] ^= self.rk[4*rnd+c][r]

def _gf128(x, y):
    R = 0xE1000000000000000000000000000000
    z = 0; v = y
    for i in range(128):
        if (x >> (127-i)) & 1: z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z

def _ghash(h, aad, ct):
    def blocks(d):
        return [d[i:i+16] + (b'\x00'*(16-len(d[i:i+16])) if len(d[i:i+16]) < 16 else b'')
                for i in range(0, len(d), 16)]
    y = 0
    for b in blocks(aad): y = _gf128(y ^ int.from_bytes(b, 'big'), h)
    for b in blocks(ct):  y = _gf128(y ^ int.from_bytes(b, 'big'), h)
    lens = (len(aad)*8).to_bytes(8, 'big') + (len(ct)*8).to_bytes(8, 'big')
    return _gf128(y ^ int.from_bytes(lens, 'big'), h)

def gcm_decrypt(key, nonce, aad, data):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(b'\x00'*16), 'big')
    j0 = nonce + b'\x00\x00\x00\x01' if len(nonce) == 12 else _ghash(h, b'', nonce).to_bytes(16, 'big')
    ct, tag = data[:-16], data[-16:]
    ctr = int.from_bytes(j0, 'big'); out = bytearray()
    for i in range(0, len(ct), 16):
        ctr = (ctr & ~0xffffffff) | ((ctr + 1) & 0xffffffff)
        out += bytes(a ^ b for a, b in zip(ct[i:i+16], aes.encrypt_block(ctr.to_bytes(16, 'big'))))
    expect = (_ghash(h, aad, ct) ^ int.from_bytes(aes.encrypt_block(j0), 'big')).to_bytes(16, 'big')
    if not hmac.compare_digest(expect, tag):
        raise ValueError('GCM tag mismatch')
    return bytes(out)

# ======================= RLE / codec =======================
def rle(p):
    out = bytearray(); i = 0; n = len(p)
    while i < n:
        t = p[i]; i += 1
        if t < 0x80:
            k = t + 1; out += p[i:i+k]; i += k
        else:
            k = (t & 0x7f) + 3
            if i >= n: break
            out += bytes([p[i]]) * k; i += 1
    return bytes(out)

T6 = bytes([0x19, 0x2f, 0x54, 0x73, 0xa6, 0xd8])

def codec(stream, dic, m6, b2, init, declen):
    tok = [b2 ^ T6[(m6+k) % 6] for k in range(5)]
    term = b2 ^ T6[(m6+5) % 6]
    out = bytearray(); i = 0; r10 = init; n = len(stream); dl = len(dic)
    while i < n:
        b = stream[i]; i += 1; cl = b ^ r10
        if cl == term: break
        kind = -1
        for k in range(5):
            if cl == tok[k]: kind = k; break
        if kind < 0: return None
        r10 = ((((r10 >> 5) | (r10 << 3)) & 0xff) + 0x3d + b) & 0xff
        if kind == 0:
            val = 0; sh = 0
            while True:
                if i >= n: return None
                d = stream[i]; i += 1; val |= (d & 0x7f) << sh
                if d < 0x80: break
                sh += 7
                if sh > 35: return None
            if i + val > n: return None
            out += stream[i:i+val]; i += val
        else:
            def rv():
                nonlocal i
                v = 0; sh = 0
                while True:
                    if i >= n: raise ValueError
                    d = stream[i]; i += 1; v |= (d & 0x7f) << sh
                    if d < 0x80: break
                    sh += 7
                    if sh > 35: raise ValueError
                return v
            try:
                o1 = rv(); l1 = rv()
            except ValueError:
                return None
            if o1 > dl or l1 > dl - o1: return None
            seg = bytearray(dic[o1:o1+l1])
            if kind == 2:
                if l1 > n - i: return None
                for j in range(l1): seg[j] ^= stream[i+j]
                i += l1
            elif kind == 3:
                if l1 > n - i: return None
                for j in range(l1): seg[j] = (seg[j] + stream[i+j]) & 0xff
                i += l1
            elif kind == 4:
                if i >= n: return None
                k4 = stream[i]; i += 1
                if not (1 <= k4 <= 7): return None
                for j in range(l1):
                    v = seg[j]; seg[j] = ((v << k4) | (v >> (8-k4))) & 0xff
            out += seg
        if len(out) > declen + 256: return None
    if i != n or len(out) != declen: return None
    return bytes(out)

# ======================= RVM3 =======================
def rol32(v, n):
    v &= 0xffffffff; n &= 31
    return ((v << n) | (v >> (32-n))) & 0xffffffff if n else v

def rvm3(prog, inp):
    n = struct.unpack_from('<I', prog, 4)[0]
    budget = struct.unpack_from('<I', prog, 8)[0]
    assert len(prog) == 8*n + 0x50
    inlen = len(inp)
    reg = [struct.unpack_from('<I', prog, 0x0c + 4*i)[0] for i in range(8)]
    pc = steps = 0; cap = 40*inlen + 100
    while pc < n:
        steps += 1
        if steps > cap: return None
        base = 0x50 + 8*pc
        op = ((budget >> ((pc & 3)*8)) & 0xff) ^ prog[base]
        dst = prog[base+1] & 7; src = prog[base+2] & 7; tgt = prog[base+3]
        imm = rol32(budget, pc & 31) ^ struct.unpack_from('<I', prog, base+4)[0]
        nx = pc + 1
        if   op == 0: reg[dst] = imm
        elif op == 1: reg[dst] = inlen
        elif op == 2: reg[dst] = inp[(imm + reg[src]) % inlen]
        elif op == 3: reg[dst] = (reg[dst] + reg[src] + imm) & 0xffffffff
        elif op == 4: reg[dst] = (reg[dst] ^ reg[src] ^ imm) & 0xffffffff
        elif op == 5: reg[dst] = (reg[dst] * (((imm ^ reg[src]) & 0xffffffff) | 1)) & 0xffffffff
        elif op == 6: reg[dst] = rol32(reg[dst], imm & 0x1f)
        elif op == 7: nx = pc + 1 if (reg[dst] & imm) == 0 else tgt
        elif op == 8: nx = tgt
        elif op == 9:
            v = (imm + reg[dst]) & 0xffffffff; s = reg[src]
            slot = (s & 3) + 3; sh = ((s % 31) + 1) & 0x1f
            if sh: v = rol32(v, sh)
            reg[slot] = (reg[slot] ^ v) & 0xffffffff
        elif op == 10:
            if reg[dst] < reg[src]: nx = tgt
        elif op == 11:
            return b''.join(struct.pack('<I', r & 0xffffffff) for r in reg)
        elif op == 12: reg[dst] = (reg[dst] + imm) & 0xffffffff
        else: return None
        pc = nx
    return None

# ======================= 主流程 =======================
def main():
    bufs = {p: open(os.path.join(ROOT, f), 'rb').read() for p, f in FILES.items()}
    otoc = open(os.path.join(ROOT, 'asset.otoc'), 'rb').read()
    bundle_id = otoc[0x70:0x80]
    index_digest = otoc[0x30:0x50]
    prog = otoc[0xe318:0xe318+0xd8]
    assert rvm3(prog, b'receipt-admission-fixture') == prog[0x2c:0x4c], 'RVM3 自检失败'
    print('[+] RVM3 自检通过')

    # ---- CB2 收集 ----
    recs = []
    for phys, buf in bufs.items():
        for off in range(0x1200, 0x10000 - 0x40, 0x200):
            h = buf[off:off+0x40]
            if h[:4] != b'CB2\x00': continue
            recs.append(dict(phys=phys, off=off,
                             slot=struct.unpack_from('<H', h, 4)[0],
                             declen=struct.unpack_from('<I', h, 8)[0],
                             clen=struct.unpack_from('<I', h, 12)[0],
                             ident=h[0x10:0x20],
                             crc=struct.unpack_from('<I', h, 0x38)[0],
                             payload=buf[off+0x40:off+0x40+struct.unpack_from('<I', h, 12)[0]]))
    print(f'[+] CB2 {len(recs)} 条')

    # ---- slot0: RLE ----
    known = {}
    for r in recs:
        if r['slot'] == 0:
            d = rle(r['payload'])
            if len(d) == r['declen'] and zlib.crc32(d) == r['crc']:
                known[(r['phys'], r['off'])] = d
    print(f'[+] slot0 解出 {len(known)} 条')

    # ---- slot1: 暴力 (字典, m6, b2) 用 crc 验证；字典池迭代扩张 ----
    # g100 组用 slot0 内容当字典，g200 组用 g100 的结果当字典，故需多轮
    pending = [r for r in recs if r['slot'] == 1]
    while pending:
        pool = list({v: 1 for v in known.values()})
        todo = []
        for r in pending:
            stream = rle(r['payload']); s0 = stream[0]
            found = False
            for dic in pool:
                if not dic: continue
                for m6 in range(6):
                    for k in range(5):
                        for b2 in range(256):
                            init = s0 ^ (b2 ^ T6[(m6+k) % 6])
                            out = codec(stream, dic, m6, b2, init, r['declen'])
                            if out is not None and zlib.crc32(out) == r['crc']:
                                known[(r['phys'], r['off'])] = out
                                found = True
                                break
                        if found: break
                    if found: break
                if found: break
            if not found:
                todo.append(r)
        if len(todo) == len(pending):
            break
        if len(todo) == 0:
            pending = []
            break
        pending = todo
    print(f'[+] CB2 全部解出 {len(known)}/{len(recs)} 条')

    # ---- JNL2 -> alias commit mount ----
    seg = otoc[0xd014:0xd014+0x1304]
    jn = struct.unpack_from('<I', seg, 0)[0]
    commit = {}; pending = {}
    for i in range(jn):
        op, param, a1, a2 = struct.unpack_from('<4I', seg, 4 + 32*i)
        if op == 0x41: pending[param] = []
        elif op == 0x63: pending.setdefault(param, []).append((a1, a2))
        elif op == 0x19:
            for u1, u2 in pending.get(param, []): commit[u1] = u2 - 0x100
        elif op == 0x7e: pending.pop(param, None)
    print(f'[+] JNL2 commit {len(commit)} 条')

    # ---- dispatch.req ----
    reqs = []
    for ln in open(os.path.join(ROOT, 'dispatch.req'), encoding='utf-8'):
        ln = ln.strip()
        if ln:
            a, p = ln.split(); reqs.append((int(a), p))

    # ---- probe：每路径的 6 条挂载准入记录 ----
    exe = os.path.join(ROOT, 'reader.exe')
    adm = {}
    for _, path in reqs:
        if path in adm: continue
        out = subprocess.run([exe, '--probe', path, ROOT], capture_output=True).stdout
        try: txt = out.decode('utf-8')
        except UnicodeDecodeError: txt = out.decode('gbk', 'replace')
        lst = []
        for ln in txt.splitlines():
            if ln.startswith('ADMITTED '):
                kv = dict(x.split('=', 1) for x in ln.split()[1:])
                lst.append({k: (int(v) if k != 'id' else v) for k, v in kv.items()})
        adm[path] = lst
    print(f'[+] probe 完成，{len(adm)} 条路径')

    # ---- ticket ----
    tk = bytearray(struct.pack('<I', len(reqs)))
    for k, (alias, path) in enumerate(reqs):
        mount = commit[0x4000 + k]
        rec = next((e for e in adm[path] if e['mount'] == mount), None)
        if rec is None: raise SystemExit(f'{path} mount {mount} 无准入记录')
        content = known.get((rec['physical'], rec['off']))
        if content is None: raise SystemExit(f'{path} 内容缺失')
        tk += hashlib.sha256(path.lower().encode()).digest()[:8]
        tk += struct.pack('<I', alias)
        tk += bytes.fromhex(rec['id'])
        tk += struct.pack('<I', rec['rid'])
        tk += struct.pack('<I', len(content))
        tk += content
    ticket = bytes(tk)
    print(f'[+] ticket {len(ticket)} 字节')

    rv = rvm3(prog, ticket)
    k1 = hashlib.sha256(b'BS2-RECOVERY\x00' + bundle_id + index_digest + rv).digest()
    print('[+] K1 =', k1.hex())

    # ---- 第一段 ----
    def rlc2_at(buf, off):
        clen = struct.unpack_from('<I', buf, off+36)[0]
        return dict(ident=buf[off+8:off+24], nonce=buf[off+24:off+36], clen=clen,
                    tag=buf[off+40:off+56], ct=buf[off+64:off+64+clen],
                    whole=buf[off:off+64+clen])

    stage1 = None
    for phys, buf in bufs.items():
        i = 0
        while stage1 is None:
            j = buf.find(b'RLC2', i)
            if j < 0: break
            i = j + 1
            if struct.unpack_from('<H', buf, j+4)[0] != 2: continue
            r = rlc2_at(buf, j)
            try:
                pt = gcm_decrypt(k1, r['nonce'], b'BS2-SEAL\x00' + bundle_id + r['ident'],
                                 r['ct'] + r['tag'])
            except ValueError:
                continue
            stage1 = json.loads(pt.decode('utf-8').rstrip())
            print(f'[+] 第一段命中 {FILES[phys]}@{j:#x}')
    if not stage1: raise SystemExit('第一段未解开')
    print('[+] stage1 =', json.dumps(stage1, ensure_ascii=False))

    # ---- 第二段 ----
    nxt = rlc2_at(bufs[stage1['next_physical']], 0x11800)
    assert nxt['ident'].hex() == stage1['next_id'], 'next_id 不匹配'
    assert hashlib.sha256(nxt['whole']).hexdigest() == stage1['next_sha256'], 'next_sha256 不匹配'
    print('[+] 第二段 next_id / next_sha256 双校验通过')

    k2 = hashlib.sha256(b'BS2-CONTINUE\x00' + k1 + bytes.fromhex(stage1['salt'])).digest()
    stage2 = json.loads(gcm_decrypt(k2, nxt['nonce'],
                                    b'BS2-SEAL\x00' + bundle_id + nxt['ident'],
                                    nxt['ct'] + nxt['tag']).decode('utf-8').rstrip())
    print('[+] stage2 =', json.dumps(stage2, ensure_ascii=False))
    print('\nFLAG =', stage2['contents'])

if __name__ == '__main__':
    main()
