#!/usr/bin/env python3
"""gbatch1.py -- three never-tested discriminants.

A) D==0 EXCESS TEST.  D = L-R has rms 5832 and kurtosis ~6.  If D were a
   smooth continuous variable, P(D==0) would be ~f(0) ~ 1e-4, i.e. ~600
   samples in 9.2M.  We OBSERVE 96349 (1.05%), which is ~150x more.  Nobody
   ever compared count(D==0) against count(D==+-1) -- the local slope tells
   us immediately whether there is a spike at zero (=> samples were FORCED
   to mono => payload) or whether D simply has a peaked density (=> nothing).

B) SEED AS A 32-BIT VALUE among pcap-derived quantities: CRC32 of each of the
   700 headers, of each frame, of the whole wav, of the concatenations, plus
   pair XOR/ADD over the 700 chunk CRCs.  A hit tells us where the seed was
   used.

C) KEYED-HASH SHUFFLE: order = argsort(keyed_hash(seed, i)).  This is a very
   common server-side "deterministic shuffle" and is completely different from
   pulling from a PRNG stream, which is all we ever tried.
"""
import pickle, json, zlib, binascii, hashlib, struct, wave
import numpy as np

# ---------- A) D near-zero -------------------------------------------------
w = wave.open("out2.wav", "rb")
a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2)
L = a[:, 0].astype(np.int32)
R = a[:, 1].astype(np.int32)
D = L - R
n = len(D)
print("=== A) D near-zero histogram (n=%d) ===" % n)
print("  D rms=%.2f  mean=%.4f" % (np.sqrt((D.astype(np.float64) ** 2).mean()), D.mean()))
print("  %8s %12s %12s   (count of D==v)" % ("v", "count", "ratio to v=0"))
c0 = int((D == 0).sum())
for v in range(0, 9):
    c = int((D == v).sum())
    cm = int((D == -v).sum())
    print("  %8d %12d %12d  |  %8d %12d %12.4f" %
          (v, c, cm, -v, cm, (cm / c0) if c0 else 0))
print("  count(|D|<=8) in D!=0 = %d" % int(((np.abs(D) <= 8) & (D != 0)).sum()))
# smooth-density estimate of the expected zero count
pos = int(((D > 0) & (D <= 8)).sum())
neg = int(((D < 0) & (D >= -8)).sum())
print("  count(0<D<=8)=%d  count(-8<=D<0)=%d" % (pos, neg))
exp0 = (pos + neg) / 16.0  # 16 unit-wide bins either side, average height
print("  expected count(D==0) from the local slope = %.1f" % exp0)
print("  OBSERVED / EXPECTED = %.1fx" % (c0 / exp0 if exp0 else float("inf")))
# same control on L (silence spike is expected there)
for nm, v_ in (("L", L), ("R", R)):
    cc0 = int((v_ == 0).sum())
    cp = int(((v_ > 0) & (v_ <= 8)).sum()) + int(((v_ < 0) & (v_ >= -8)).sum())
    print("  control %s: count0=%d  local-slope expected=%.1f  ratio=%.2fx" %
          (nm, cc0, cp / 16.0, cc0 / (cp / 16.0) if cp else 0))

# clustering of the zeros: uniform-random null vs observed
z = np.flatnonzero(D == 0)
gaps = np.diff(z)
print("  zeros=%d  uniform-null mean gap would be %.1f  observed %.1f  (%.2fx)" %
      (len(z), n / max(len(z), 1), gaps.mean(), gaps.mean() / (n / max(len(z), 1))))
print("  run-length mean = %.2f  => zeros are %s" %
      (len(z) / max(len(np.flatnonzero(np.diff(z) > 1)) + 1, 1),
       "clustered" if gaps.mean() > 2.5 * n / max(len(z), 1) else "not clustered"))

# per-block zero density sequence: is it bimodal ON/OFF or continuous?
P = 8000
nb = n // P
zb = (D[:nb * P].reshape(nb, P) == 0).sum(axis=1).astype(np.float64)
print("\n  per-8000-block count of D==0 : min=%d max=%d mean=%.2f sd=%.2f" %
      (zb.min(), zb.max(), zb.mean(), zb.std()))
print("  distinct values=%d" % len(np.unique(zb)))
print("  zero-count blocks=%d / %d" % (int((zb == 0).sum()), nb))
print("  hist (bins of 8): %s" % np.histogram(zb, bins=12, range=(0, 96))[0].tolist())

# ---------- B) seed as a value ---------------------------------------------
print("\n=== B) seed as a 32-bit value in pcap-derived data ===")
SEED = 0x51A7C3D1
st, chunks = pickle.load(open("_chunks.pkl", "rb"))
print("  chunks=%d" % len(chunks))
crcs, hdrs, frames = [], [], []
for i in range(len(chunks)):
    body = chunks[i]
    # reconstruct the 28-byte header from the raw frame if available
    crcs.append(binascii.crc32(body) & 0xFFFFFFFF)
hits = []
def chk(name, val):
    val &= 0xFFFFFFFF
    if val == SEED:
        hits.append(name)

wavbytes = open("out2.wav", "rb").read()
chk("crc32(out2.wav)", binascii.crc32(wavbytes))
for name, data in (("crc-list u32le", b"".join(struct.pack("<I", c) for c in crcs)),
                   ("crc-list u32be", b"".join(struct.pack(">I", c) for c in crcs)),
                   ("bodycat", b"".join(chunks[i] for i in range(len(chunks))))):
    chk("crc32(%s)" % name, binascii.crc32(data))
chk("xor(all crcs)", np.bitwise_xor.reduce(np.array(crcs, dtype=np.uint64)))
chk("sum(all crcs)", sum(crcs) & 0xFFFFFFFF)
for algo in ("md5", "sha1", "sha256"):
    for name, data in (("crc-list u32le", b"".join(struct.pack("<I", c) for c in crcs)),):
        d = getattr(hashlib, algo)(data).digest()
        chk("%s(%s)[:4]be" % (algo, name), struct.unpack(">I", d[:4])[0])
        chk("%s(%s)[:4]le" % (algo, name), struct.unpack("<I", d[:4])[0])
# pair XOR / ADD over chunk CRCs
arr = np.array(crcs, dtype=np.uint64)
best = None
for op, fn in (("xor", lambda x, y: x ^ y), ("add", lambda x, y: (x + y) & 0xFFFFFFFF),
               ("sub", lambda x, y: (x - y) & 0xFFFFFFFF)):
    M = fn(arr[:, None], arr[None, :])
    ii = np.argwhere(M == SEED)
    print("  pair %s over 700 chunk CRCs: %d hits" % (op, len(ii)))
    if len(ii):
        hits.append("pair %s of chunk crcs %s" % (op, ii[:5].tolist()))
print("  SEED-as-value HITS: %s" % (hits if hits else "NONE"))

# is the seed == crc32 of any 28-byte header? (need real headers -> rebuild)
print("  (header CRC needs the pre-slice frame bytes; covered by lead's crc-seq test)")

# ---------- C) keyed-hash shuffle ------------------------------------------
print("\n=== C) keyed-hash shuffle (argsort of hash(seed,i)) ===")
try:
    start = json.loads(st.decode() if isinstance(st, (bytes, bytearray)) else json.dumps(st))
except Exception:
    start = json.loads(st)
order = start["order"]
print("  observed order[:12] = %s" % order[:12])
M64 = (1 << 64) - 1
M32 = (1 << 32) - 1


def splitmix64(x):
    x = (x + 0x9E3779B97F4A7C15) & M64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)


def fmix32(h):
    h &= M32
    h ^= h >> 16
    h = (h * 0x85EBCA6B) & M32
    h ^= h >> 13
    h = (h * 0xC2B2AE35) & M32
    h ^= h >> 16
    return h


N = len(order)
cands = {}
cands["splitmix64(seed+i)"] = [splitmix64(SEED + i) for i in range(N)]
cands["splitmix64(seed^i)"] = [splitmix64(SEED ^ i) for i in range(N)]
cands["fmix32(seed+i)"] = [fmix32(SEED + i) for i in range(N)]
cands["fmix32(seed^i)"] = [fmix32(SEED ^ i) for i in range(N)]
cands["seed*i mod 2^32"] = [(SEED * (i + 1)) & M32 for i in range(N)]
cands["md5(seed_le+i)"] = [int.from_bytes(hashlib.md5(struct.pack("<I", SEED) + struct.pack("<I", i)).digest()[:8], "big") for i in range(N)]
cands["md5(seed_be+i)"] = [int.from_bytes(hashlib.md5(struct.pack(">I", SEED) + struct.pack(">I", i)).digest()[:8], "big") for i in range(N)]
cands["sha256(seed_le+i)"] = [int.from_bytes(hashlib.sha256(struct.pack("<I", SEED) + struct.pack("<I", i)).digest()[:8], "big") for i in range(N)]
cands["md5(str(seed)+':'+str(i))"] = [int.from_bytes(hashlib.md5(("%d:%d" % (SEED, i)).encode()).digest()[:8], "big") for i in range(N)]
cands["md5(hexseed+i)"] = [int.from_bytes(hashlib.md5(("%s:%d" % (hex(SEED), i)).encode()).digest()[:8], "big") for i in range(N)]

for name, keys in cands.items():
    p = np.argsort(np.array(keys, dtype=np.float64), kind="stable").tolist()
    m = sum(1 for j in range(12) if p[j] == order[j])
    first = [j for j in range(12) if p[j] != order[j]]
    print("  %-24s prefix=%s  match12=%d/12 firstmismatch=%s" %
          (name, p[:12], m, first[0] if first else 12))
