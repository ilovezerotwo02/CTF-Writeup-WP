#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# deep.py -- A) raw POST/GET bytes  B) header-template diff  C) TCP overlap/conflict
#           D) PRNG-noise lowpass correlation with D and S
import numpy as np, struct, collections, hashlib
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

SEED = 0x51A7C3D1
data = open(VS + "/chal.pcapng", "rb").read()

# ---------------- parse pcapng -> packets ----------------
recs = []
off = 0
while off + 12 <= len(data):
    bt = struct.unpack_from("<I", data, off)[0]
    blen = struct.unpack_from("<I", data, off+4)[0]
    if blen < 12: break
    if bt == 6:
        tsh, tsl, caplen = struct.unpack_from("<III", data, off+12)
        recs.append((((tsh << 32) | tsl), data[off+28:off+28+caplen]))
    off += blen
P("EPBs", len(recs))

pk = []
for ts, b in recs:
    if len(b) < 34 or struct.unpack_from(">H", b, 12)[0] != 0x0800: continue
    ip = b[14:]
    ihl = (ip[0] & 0xF)*4
    tot = struct.unpack_from(">H", ip, 2)[0]
    if ip[9] != 6: continue
    tcp = ip[ihl:tot]
    if len(tcp) < 20: continue
    sport, dport, seq, ack = struct.unpack_from(">HHII", tcp, 0)
    of2 = struct.unpack_from(">H", tcp, 12)[0]
    doff = (of2 >> 12)*4
    flags = of2 & 0x1FF
    pk.append(dict(ts=ts, src=ip[12:16], dst=ip[16:20], sport=sport, dport=dport,
                   seq=seq, ack=ack, flags=flags, opts=tcp[20:doff],
                   pl=tcp[doff:], win=struct.unpack_from(">H", tcp, 14)[0]))
P("TCP pkts", len(pk))

# ---------------- C) overlap / conflict ----------------
P("\n=== C) TCP overlap & conflicting-byte detection ===")
groups = collections.defaultdict(list)
for p in pk:
    key = (p['src'], p['sport'], p['dst'], p['dport'])
    if p['pl']:
        groups[key].append(p)
P("direction groups with payload", len(groups))
conflicts = 0; overlaps = 0; detail = []
for key, segs in groups.items():
    isn = None
    # infer base from smallest seq with SYN? use first seg seq as base, handle wrap later
    # find SYN in this direction
    for p in pk:
        if (p['src'], p['sport']) == (key[0], key[1]) and p['flags'] & 0x02:
            isn = (p['seq'] + 1) & 0xFFFFFFFF
            break
    if isn is None: isn = min(s['seq'] for s in segs)
    cov = {}
    for s in segs:
        o = ((s['seq'] - isn + 0x80000000) & 0xFFFFFFFF) - 0x80000000
        for i, c in enumerate(s['pl']):
            k = o + i
            if k in cov:
                if cov[k] != c:
                    conflicts += 1
                    if len(detail) < 10: detail.append((key, k, cov[k], c))
                else:
                    overlaps += 1
            else:
                cov[k] = c
P("overlapping bytes %d ; conflicting bytes %d" % (overlaps, conflicts))
P("detail:", detail[:5])

# ---------------- A) raw bytes of first connections ----------------
P("\n=== A) raw HTTP of POST /api/start connection ===")
# rebuild per-connection payloads in seq order
conns = collections.defaultdict(lambda: collections.defaultdict(dict))
for p in pk:
    if not p['pl']: continue
    k = (p['src'], p['sport'], p['dst'], p['dport'])
    conns[k][p['seq']] = p['pl']
P("conn dirs", len(conns))

found_post = False
for k, segs in conns.items():
    if not any(b'/api/start' in v for v in segs.values()): continue
    blob = b"".join(segs[s] for s in sorted(segs))
    P("--- dir %s:%d -> %s:%d  (%d bytes) ---" % (k[0][0], k[1], k[2][0], k[3], len(blob)))
    P(repr(blob[:400]))
    P("...TAIL...")
    P(repr(blob[-200:]))
    found_post = True
    if sum(1 for _ in [1]) and len([1]) >= 1:
        pass
    # only first
    if found_post:
        found_post = "done"
        break

P("\n=== A2) all request-header templates (unique) ===")
reqs = []
for k, segs in conns.items():
    blob = b"".join(segs[s] for s in sorted(segs))
    i = blob.find(b"HTTP/1.1")
    first = blob.find(b"GET ") if blob.find(b"GET ") >= 0 else blob.find(b"POST ")
    if first < 0: continue
    head = blob[first:blob.find(b"\r\n\r\n", first)+4] if b"\r\n\r\n" in blob[first:] else blob[first:first+800]
    reqs.append(head)
P("requests found", len(reqs))
tpl = collections.Counter()
for h in reqs:
    lines = h.split(b"\r\n")
    first = lines[0]
    # normalize digits in path
    import re
    normfirst = re.sub(rb"/\d+$", b"/<id>", first)
    rest = tuple(re.sub(rb":.*", b":", l) for l in lines[1:] if l)
    tpl[(normfirst, rest)] += 1
for (nf, rest), c in tpl.most_common(20):
    P("  x%-4d %r  headers=%s" % (c, nf, [r.decode('latin1') for r in rest]))

# ---------------- D) PRNG noise correlation ----------------
P("\n=== D) PRNG(seed) lowpass-noise vs D / S ===")
raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.float64); R = raw[1::2].astype(np.float64)
n = L.shape[0]; FS = 48000
S = (L+R)/2.0; D = (L-R)/2.0

def lowpass(x, fc, fs=FS):
    N = 1 << int(np.ceil(np.log2(len(x))))
    X = np.fft.rfft(x, N)
    f = np.fft.rfftfreq(N, 1.0/fs)
    X[f > fc] = 0
    return np.fft.irfft(X, N)[:len(x)]

def highpass(x, fc, fs=FS):
    return x - lowpass(x, fc, fs)

def norm(x):
    x = x - x.mean()
    return x / (np.linalg.norm(x) + 1e-12)

Dn = norm(D); Sn = norm(S)
Dband = norm(lowpass(D, 1800) - lowpass(D, 300))
Sband = norm(lowpass(S, 1800) - lowpass(S, 300))

EXTRACT = {
  "mt_hi16": lambda rs, n: rs.randint(-32768, 32768, n, dtype=np.int32).astype(np.float64),
  "mt_lo16signed": lambda rs, n: ((rs.randint(0, 65536, n, dtype=np.int32) - 32768)).astype(np.float64),
  "mt_float": lambda rs, n: rs.random_sample(n) - 0.5,
}
for ename, ef in EXTRACT.items():
    rs = np.random.RandomState(SEED)
    w = ef(rs, n)
    for fc in (400, 800, 1600, 3000, 8000):
        wn = norm(lowpass(w, fc))
        c1 = float(np.dot(wn, Dn)); c2 = float(np.dot(wn, Sn))
        c3 = float(np.dot(norm(lowpass(w,1800)-lowpass(w,300)), Dband))
        P("  %-14s fc=%-5d corr(w, D)=%+.5f  corr(w,S)=%+.5f  band-band=%+.5f" % (ename, fc, c1, c2, c3))
    # lag search up to +-2000 samples
    wn = norm(lowpass(w, 1600))
    best = (0, 0)
    N = 1 << 20
    cc = np.fft.irfft(np.fft.rfft(Dn[:N], N) * np.conj(np.fft.rfft(wn[:N], N)), N)
    seg = np.concatenate((cc[-2000:], cc[:2001]))
    lags = np.arange(-2000, 2001)
    j = int(np.argmax(np.abs(seg)))
    P("     best |corr| over lag+-2000 : %.5f at lag %d" % (abs(seg[j]), lags[j]))

# convert to wav-independent check: does highpass residual look like PN?
resid = highpass(S, 3300)
P("\n=== D2) S highpass(3300) residual ===")
P("rms %.1f  (rms S %.1f)  flatness? mean %.3e" % (np.sqrt(np.mean(resid**2)), np.sqrt(np.mean(S**2)), np.abs(resid).mean()))
rn = norm(resid)
for ename in ("mt_hi16", "mt_float"):
    rs = np.random.RandomState(SEED); w = EXTRACT[ename](rs, n)
    P("  %s corr(resid_hp, raw w)=%+.5f  corr(hp, lowpass(w,8000))=%+.5f" % (
        ename, float(np.dot(rn, norm(w))), float(np.dot(rn, norm(lowpass(w, 8000))))))

open(VS + "/_deep.txt", "w").write("\n".join(out))
print("done")
