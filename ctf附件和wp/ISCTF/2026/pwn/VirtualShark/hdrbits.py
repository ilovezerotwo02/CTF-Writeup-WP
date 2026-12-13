#!/usr/bin/env python3
"""hdrbits.py -- the two header bytes NOBODY reads.

CRITICAL OBSERVATION
  The official front-end JS parses, at offsets 6..27, only:
      transfer(6..13) seq(14..17) total(18..21) declen(22..23) crc(24..27)
  It never reads:
      offset 4 : ver   (1 byte)
      offset 5 : flags (1 byte)
  and the CRC at 24..27 covers ONLY the body (verified: crc32(body) matches,
  crc32(hdr+body) does not).
  => ver and flags are 2 bytes per chunk * 700 chunks = 1400 bytes that are
     unchecked by any integrity mechanism and ignored by the client.
  This has never been tested.  We dump them.
"""
import pickle, sys, collections

chunks_path = "_chunks.pkl"
with open(chunks_path, "rb") as f:
    start_json, bodies = pickle.load(f)

print("chunks loaded: %d" % len(bodies))
ids = sorted(bodies)
print("id range: %d..%d" % (ids[0], ids[-1]))

# ---- extract offset 4 and 5 for every chunk ----
ver = {}
flags = {}
magic_ok = 0
hdr_lens = collections.Counter()
for i in ids:
    b = bodies[i]
    if len(b) < 28:
        print("  !! chunk %d too short (%d)" % (i, len(b)))
        continue
    if b[:4] != b"RWV1":
        print("  !! chunk %d bad magic %r" % (i, b[:4]))
        continue
    magic_ok += 1
    ver[i] = b[4]
    flags[i] = b[5]

print("magic_ok=%d" % magic_ok)

print("\n=== offset 4 (ver) ===")
cv = collections.Counter(ver.values())
print("distinct: %s" % sorted(cv.items()))
if len(cv) > 1:
    print("  length of varying sequence: %d" % len(ver))
    print("  values in id order: %s" % [ver[i] for i in ids][:200])

print("\n=== offset 5 (flags) ===")
cf = collections.Counter(flags.values())
print("distinct: %s" % sorted(cf.items()))
for v, c in sorted(cf.items()):
    pos = [i for i in ids if flags[i] == v]
    print("  flags=0x%02x count=%d  first20 ids=%s" % (v, c, pos[:20]))

# ---- try to read them as payload, in several orders ----
def scan(name, raw):
    print("\n--- %s (len=%d) ---" % (name, len(raw)))
    print("  hex head: %s" % raw[:64].hex())
    pr = sum(32 <= c < 127 or c in (9, 10, 13) for c in raw) / max(1, len(raw))
    print("  printable frac = %.3f" % pr)
    for m in (b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
              b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"7z", b"Rar!", b"\x7fELF",
              b"RIFF", b"WAVE"):
        p = raw.find(m)
        if p >= 0:
            print("  *** MAGIC %r at %d : %r" % (m, p, raw[p:p + 80]))
    # also try XOR/rot recovery hints
    return raw

# order A: by id, ver then flags interleaved
rawA = b"".join(bytes([ver[i], flags[i]]) for i in ids)
scan("A: id order, [ver,flags] interleaved", rawA)

# order B: all vers, then all flags
rawB = bytes(ver[i] for i in ids) + bytes(flags[i] for i in ids)
scan("B: all ver then all flags", rawB)

# order C: all flags then all vers
rawC = bytes(flags[i] for i in ids) + bytes(ver[i] for i in ids)
scan("C: all flags then all ver", rawC)

# order D: flags only (ver is probably constant)
scan("D: flags only", bytes(flags[i] for i in ids))
scan("E: ver only", bytes(ver[i] for i in ids))

# order F: by capture order (the 'order' array)
try:
    import json
    man = json.loads(start_json)
    print("\nmanifest order available: %d entries" % len(man["order"]))
    ordr = man["order"]
    rawF = b"".join(bytes([ver[i], flags[i]]) for i in ordr if i in ver)
    scan("F: capture order, [ver,flags]", rawF)
    scan("G: capture order, flags only", bytes(flags[i] for i in ordr if i in flags))
    scan("H: capture order, ver only", bytes(ver[i] for i in ordr if i in ver))
except Exception as e:
    print("order array unavailable: %r" % e)

# ---- bit-composed streams: ver bit0, flags bit0..7 ----
print("\n=== bit-plane streams from ver/flags ===")
import numpy as np
MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
          b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"\x7fELF"]


def bits_to_bytes(bits):
    bits = np.asarray(bits, dtype=np.uint8)
    nb = len(bits) // 8 * 8
    return np.packbits(bits[:nb]).tobytes()


hits = 0
for srcname, src in (("ver", ver), ("flags", flags)):
    for ordername, seq in (("id", ids),):
        for bit in range(8):
            for pol in (0, 1):
                bits = [((src[i] >> bit) & 1) ^ pol for i in seq]
                bs = bits_to_bytes(bits)
                for m in MAGICS:
                    p = bs.find(m)
                    if p >= 0:
                        hits += 1
                        print("  HIT %s/%s bit%d pol%d %r @%d %r" %
                              (srcname, ordername, bit, pol, m, p, bs[p:p + 64]))
print("bit-plane magic hits: %d" % hits)

# ---- also dump EVERY header field for all 700, to find any other varying field ----
print("\n=== full header field variance across 700 chunks ===")
import struct
fields = {"ver": [], "flags": [], "transfer": [], "seq": [], "total": [],
          "declen": [], "crc": []}
for i in ids:
    h = bodies[i][:28]
    fields["ver"].append(h[4])
    fields["flags"].append(h[5])
    fields["transfer"].append(h[6:14])
    fields["seq"].append(struct.unpack(">I", h[14:18])[0])
    fields["total"].append(struct.unpack(">I", h[18:22])[0])
    fields["declen"].append(struct.unpack(">H", h[22:24])[0])
    fields["crc"].append(struct.unpack(">I", h[24:28])[0])

for k, v in fields.items():
    if k in ("transfer",):
        uniq = set(v)
        print("  %-9s distinct=%d  %s" % (k, len(uniq),
              [x.hex() for x in list(uniq)[:4]]))
    elif k == "crc":
        print("  %-9s distinct=%d (expected: all different)" % (k, len(set(v))))
    else:
        uniq = sorted(set(v))
        print("  %-9s distinct=%d  %s%s" % (k, len(uniq), uniq[:12],
              " ..." if len(uniq) > 12 else ""))
