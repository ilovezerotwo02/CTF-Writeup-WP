#!/usr/bin/env python3
"""tokenseed.py -- three gaps left on the LIVE server + the seed.

GAP 1: does the ORIGINAL pcap token still resolve?
       If yes, transfers persist -> the server may hold more than one transfer,
       and a seed-derived token could address the "real" file.

GAP 2: seed -> token, in every plausible encoding (the token is base64url of
       16 bytes: 22 chars + '==').  We tested query/header/JSON, never the
       TOKEN PATH lookups derived from the seed.

GAP 3: AES on the 16-byte session_id.  session_id decodes to exactly one AES
       block (f052a212e75d457ff4ea1040ce22d148).  We tried RC4/ChaCha as
       keystreams but never AES-ECB/CBC with seed-derived keys.
"""
import base64, hashlib, json, struct, urllib.request, urllib.error

HOST = "http://124.220.156.143:8000"
SEED = 0x51A7C3D1
SEED_BE = struct.pack(">I", SEED)
SEED_LE = struct.pack("<I", SEED)


def req(path, method="GET", data=None, headers=None, timeout=15):
    h = {"User-Agent": "Mozilla/5.0"}
    if headers:
        h.update(headers)
    r = urllib.request.Request(HOST + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read()
        except Exception:
            return e.code, b""
    except Exception as e:
        return -1, repr(e).encode()


print("=" * 78)
print("GAP 1: original pcap token")
print("=" * 78)
PCAP_TOKENS = ["8FKiEuddRX_06hBAziLRSA", "zecGTk3cIN6Ke7BFKtaSJg"]
for t in PCAP_TOKENS:
    for cid in [0, 1, 699, 700, -1, 100000]:
        st, b = req("/api/chunk/%s/%s" % (t, cid))
        tag = ""
        if st == 200 and len(b) > 28:
            tag = " RWV1=%s seq=%d" % (b[:4] == b"RWV1",
                                       struct.unpack(">I", b[14:18])[0])
        print("  /api/chunk/%-24s/%-8s -> %s len=%d%s" % (t, cid, st, len(b), tag))

print("\n" + "=" * 78)
print("GAP 2: seed-derived token candidates (path lookup)")
print("=" * 78)
cands = []
for name, raw in [
    ("SEED_BE*4", SEED_BE * 4),
    ("SEED_LE*4", SEED_LE * 4),
    ("SEED_BE+zeros12", SEED_BE + b"\x00" * 12),
    ("zeros12+SEED_BE", b"\x00" * 12 + SEED_BE),
    ("md5(SEED_BE)", hashlib.md5(SEED_BE).digest()),
    ("md5(SEED_LE)", hashlib.md5(SEED_LE).digest()),
    ("md5(b'51a7c3d1')", hashlib.md5(b"51a7c3d1").digest()),
    ("md5(b'0x51a7c3d1')", hashlib.md5(b"0x51a7c3d1").digest()),
    ("md5(b'51A7C3D1')", hashlib.md5(b"51A7C3D1").digest()),
    ("md5(b'1369949137')", hashlib.md5(b"1369949137").digest()),
    ("sha256(SEED_BE)[:16]", hashlib.sha256(SEED_BE).digest()[:16]),
    ("md5(b'B1ueSh@rk')", hashlib.md5(b"B1ueSh@rk").digest()),
]:
    cands.append((name, raw))

seen = set()
for name, raw in cands:
    for enc, s in [
        ("b64url", base64.urlsafe_b64encode(raw).decode().rstrip("=")),
        ("b64std", base64.b64encode(raw).decode().rstrip("=")),
        ("hex", raw.hex()),
        ("HEX", raw.hex().upper()),
    ]:
        if s in seen:
            continue
        seen.add(s)
        st, b = req("/api/chunk/%s/0" % s)
        if st != 404:
            print("  *** %-20s %-6s %-28s -> %s len=%d" % (name, enc, s, st, len(b)))
        elif len(s) == 22:
            print("  %-20s %-6s %-28s -> 404" % (name, enc, s))
print("  tried %d distinct token strings" % len(seen))

print("\n" + "=" * 78)
print("GAP 2b: transfer_id endpoint? /api/transfer/<id>")
print("=" * 78)
for path in ["/api/transfer/0fdfbeb272ee88e8", "/api/transfer/99b032f7b6a894cc",
             "/api/file/0fdfbeb272ee88e8", "/api/download/0fdfbeb272ee88e8",
             "/api/chunks/0fdfbeb272ee88e8"]:
    st, b = req(path)
    print("  %-40s -> %s len=%d" % (path, st, len(b)))

print("\n" + "=" * 78)
print("GAP 3: AES on session_id (16 bytes) with seed-derived keys")
print("=" * 78)
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    HAVE = True
except Exception:
    try:
        from Crypto.Cipher import AES as _AES
        HAVE = "pycrypto"
    except Exception:
        HAVE = False
print("  crypto available: %s" % HAVE)

SID = bytes.fromhex("f052a212e75d457ff4ea1040ce22d148")
TID = bytes.fromhex("99b032f7b6a894cc")
print("  SID=%s  TID=%s" % (SID.hex(), TID.hex()))

KEYS = {
    "SEED_BE*4": SEED_BE * 4,
    "SEED_LE*4": SEED_LE * 4,
    "SEED_BE+0": SEED_BE + b"\x00" * 12,
    "0+SEED_BE": b"\x00" * 12 + SEED_BE,
    "md5(SEED_BE)": hashlib.md5(SEED_BE).digest(),
    "md5(SEED_LE)": hashlib.md5(SEED_LE).digest(),
    "md5('51a7c3d1')": hashlib.md5(b"51a7c3d1").digest(),
    "md5('0x51a7c3d1')": hashlib.md5(b"0x51a7c3d1").digest(),
    "md5('51A7C3D1')": hashlib.md5(b"51A7C3D1").digest(),
    "md5('1369949137')": hashlib.md5(b"1369949137").digest(),
    "md5('B1ueSh@rk')": hashlib.md5(b"B1ueSh@rk").digest(),
    "md5('VirtualShark')": hashlib.md5(b"VirtualShark").digest(),
}

if HAVE:
    def dec(key, data, mode="ecb"):
        if HAVE is True:
            c = Cipher(algorithms.AES(key), modes.ECB()).decryptor()
            return c.update(data) + c.finalize()
        else:
            return _AES.new(key, _AES.MODE_ECB).decrypt(data)

    def printable(p):
        return sum(1 for c in p if 32 <= c < 127) / max(len(p), 1)

    for name, k16 in KEYS.items():
        k32 = hashlib.sha256(k16).digest()
        for kn, key in (("k16", k16), ("sha256", k32)):
            for target, tn in ((SID, "SID"), (TID + b"\x00" * 8, "TID+0")):
                try:
                    p = dec(key, target)
                except Exception as e:
                    continue
                pr = printable(p)
                mark = ""
                if pr > 0.85 or any(m in p for m in (b"ISCTF", b"flag", b"{")):
                    mark = "   <<< READABLE"
                print("  %-22s %-7s keylen=%d %-6s -> %s pr=%.2f%s" %
                      (name, kn, len(key), tn, p.hex(), pr, mark))
                q = p[::-1]
                if printable(q) > 0.85:
                    print("      reversed readable: %r" % q)
else:
    print("  no crypto lib; install with pip")
