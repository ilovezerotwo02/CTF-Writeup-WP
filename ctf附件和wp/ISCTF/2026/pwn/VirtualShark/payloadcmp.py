#!/usr/bin/env python3
"""payloadcmp.py -- is the chunk PAYLOAD (bytes 28..) identical across sessions?

If YES: the audio is deterministic; the seed plays no role in content.
If NO : every session gets a different WAV, the server IS seeded, and the pcap
        captured one particular seed's output -> the seed hint becomes the key.

Also compares live payload against the pcap payload, byte for byte.
"""
import urllib.request, urllib.error, json, hashlib, pickle, sys

HOST = "http://124.220.156.143:8000"


def get(url, method="GET", data=None, headers=None, timeout=20):
    h = {"User-Agent": "Mozilla/5.0"}
    if headers:
        h.update(headers)
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        resp = urllib.request.urlopen(r, timeout=timeout)
        return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, (e.read() if e else b"")
    except Exception as e:
        return -1, repr(e).encode()


# ---- pcap reference ----
with open("_chunks.pkl", "rb") as f:
    _, pcap_bodies = pickle.load(f)
PCAP = {i: pcap_bodies[i][28:] for i in pcap_bodies}
print("pcap payloads: %d chunks, total payload = %d" %
      (len(PCAP), sum(len(v) for v in PCAP.values())))

PROBE = [0, 1, 2, 123, 350, 500, 698, 699]

print("\n" + "=" * 78)
print("A) fetch the same chunk ids from 6 independent sessions")
print("=" * 78)
sessions = []
for k in range(6):
    st, body = get(HOST + "/api/start", "POST", b"")
    m = json.loads(body)
    sessions.append((m["session_id"], m["transfer_id"]))
    print("  session %d sid=%s tid=%s" % (k, m["session_id"], m["transfer_id"]))

tab = {}   # id -> list of payload hashes across sessions
for sid, tid in sessions:
    for cid in PROBE:
        st, b = get("%s/api/chunk/%s/%d" % (HOST, sid, cid))
        if st != 200 or len(b) < 28:
            print("  !! %s/%d status=%s len=%s" % (sid, cid, st, len(b)))
            continue
        if b[:4] != b"RWV1":
            print("  !! %s/%d bad magic %r" % (sid, cid, b[:4]))
            continue
        pay = b[28:]
        tab.setdefault(cid, []).append((sid, hashlib.md5(pay).hexdigest(), len(pay), pay))

print("\n%-5s %-8s %s" % ("id", "nhash", "distinct payload md5 across sessions"))
all_same = True
for cid in PROBE:
    if cid not in tab:
        continue
    hs = [h for _, h, _, _ in tab[cid]]
    uniq = set(hs)
    if len(uniq) != 1:
        all_same = False
    print("%-5d %-8d %d distinct: %s" %
          (cid, len(hs), len(uniq), [h[:10] for h in sorted(uniq)]))
print("\nALL PAYLOADS IDENTICAL ACROSS SESSIONS: %s" % all_same)

print("\n" + "=" * 78)
print("B) live payload vs PCAP payload, byte for byte")
print("=" * 78)
for cid in PROBE:
    if cid not in tab or cid not in PCAP:
        continue
    live = tab[cid][0][3]
    ref = PCAP[cid]
    same = live == ref
    if same:
        print("  id=%-4d len=%d  IDENTICAL to pcap" % (cid, len(live)))
    else:
        n = min(len(live), len(ref))
        diff = [i for i in range(n) if live[i] != ref[i]]
        print("  id=%-4d len live=%d ref=%d  DIFFERS at %d/%d bytes  first=%s" %
              (cid, len(live), len(ref), len(diff), n, diff[:12]))
        # show first differing region
        if diff:
            p = diff[0]
            print("        live[%d:%d] = %s" % (p, p + 24, live[p:p + 24].hex()))
            print("        ref [%d:%d] = %s" % (p, p + 24, ref[p:p + 24].hex()))

print("\n" + "=" * 78)
print("C) header fields across sessions (transfer must vary, rest must not)")
print("=" * 78)
import struct
for sid, tid in sessions[:3]:
    st, b = get("%s/api/chunk/%s/0" % (HOST, sid))
    if st != 200:
        print("  %s -> %s" % (sid, st)); continue
    h = b[:28]
    print("  sid=%s" % sid)
    print("    magic=%r ver=%d flags=%d transfer=%s seq=%d total=%d declen=%d crc=%08x" %
          (h[:4], h[4], h[5], h[6:14].hex(), struct.unpack(">I", h[14:18])[0],
           struct.unpack(">I", h[18:22])[0], struct.unpack(">H", h[22:24])[0],
           struct.unpack(">I", h[24:28])[0]))

print("\n" + "=" * 78)
print("D) EXACT declaration length of the last chunk, and full length accounting")
print("=" * 78)
sid = sessions[0][0]
st, b = get("%s/api/chunk/%s/699" % (HOST, sid))
if st == 200:
    h = b[:28]
    declen = struct.unpack(">H", h[22:24])[0]
    print("  chunk699: http len=%d declen=%d -> 28+declen=%d  match=%s" %
          (len(b), declen, 28 + declen, 28 + declen == len(b)))
tot = 0
for i in range(700):
    if i < len(PCAP):
        tot += len(PCAP[i])
print("  pcap payload total = %d   wav_size = 36877868   diff = %d" %
      (tot, 36877868 - tot))
print("  (0 means every payload byte landed in the wav, RIFF header included)")
