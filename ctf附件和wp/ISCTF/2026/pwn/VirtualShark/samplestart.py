#!/usr/bin/env python3
"""samplestart.py -- is the server's `order` permutation driven by seed 0x51A7C3D1?

We can reach the live service, so instead of guessing we sample many /api/start
manifests and test the seed against every standard permutation generator, and
also test whether session_id / transfer_id are derived from the seed.
"""
import json, os, random, sys
import urllib.request
import numpy as np

SEED = 0x51A7C3D1
HOST = "http://124.220.156.143:8000"
N_SAMPLES = 40
CACHE = "/home/zerotwo/isctf4/vs/_starts.json"


def fetch(n=N_SAMPLES):
    if os.path.exists(CACHE):
        d = json.load(open(CACHE))
        if len(d) >= n:
            print("cache hit: %d manifests" % len(d))
            return d
    out = []
    for i in range(n):
        req = urllib.request.Request(HOST + "/api/start", method="POST",
                                     headers={"Cache-Control": "no-store"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                out.append(json.loads(r.read()))
        except Exception as e:
            print("  fetch %d failed: %r" % (i, e))
        if (i + 1) % 10 == 0:
            print("  fetched %d" % (i + 1), flush=True)
    json.dump(out, open(CACHE, "w"))
    return out


def gens(seed, N):
    """yield (name, permutation)"""
    yield "py_shuffle", None
    yield "py_sample", None
    yield "py_getrandbits", None
    yield "py_randrange", None
    yield "py_random_sort", None
    yield "np_permutation", None
    yield "np_shuffle", None
    yield "np_default_rng", None
    yield "lcg_nr", None
    yield "lcg_ansi", None
    yield "lcg_msvc", None
    yield "xorshift32", None
    yield "glibc_rand", None


def build(name, seed, N):
    if name == "py_shuffle":
        p = list(range(N)); random.Random(seed).shuffle(p); return p
    if name == "py_sample":
        return random.Random(seed).sample(range(N), N)
    if name == "py_getrandbits":
        r = random.Random(seed); p = list(range(N))
        for i in range(N - 1, 0, -1):
            j = r.getrandbits(32) % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "py_randrange":
        r = random.Random(seed); p = list(range(N))
        for i in range(N - 1, 0, -1):
            j = r.randrange(i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "py_random_sort":
        r = random.Random(seed)
        return sorted(range(N), key=lambda _: r.random())
    if name == "np_permutation":
        return np.random.RandomState(seed).permutation(N).tolist()
    if name == "np_shuffle":
        p = np.arange(N); np.random.RandomState(seed).shuffle(p); return p.tolist()
    if name == "np_default_rng":
        return np.random.default_rng(seed).permutation(N).tolist()
    if name == "lcg_nr":
        s = seed; p = list(range(N))
        for i in range(N - 1, 0, -1):
            s = (s * 1103515245 + 12345) & 0xFFFFFFFF
            j = (s >> 1) % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "lcg_ansi":
        s = seed; p = list(range(N))
        for i in range(N - 1, 0, -1):
            s = (s * 1103515245 + 12345) & 0x7FFFFFFF
            j = s % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "lcg_msvc":
        s = seed; p = list(range(N))
        for i in range(N - 1, 0, -1):
            s = (s * 214013 + 2531011) & 0xFFFFFFFF
            j = (s >> 16) % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "xorshift32":
        s = seed; p = list(range(N))
        for i in range(N - 1, 0, -1):
            s ^= (s << 13) & 0xFFFFFFFF
            s ^= s >> 17
            s ^= (s << 5) & 0xFFFFFFFF
            s &= 0xFFFFFFFF
            j = s % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    if name == "glibc_rand":
        # glibc TYPE_3 additive feedback
        r = [0] * 344
        r[0] = seed
        for i in range(1, 31):
            r[i] = (16807 * r[i - 1]) % 2147483647
            if r[i] < 0:
                r[i] += 2147483647
        for i in range(31, 34):
            r[i] = r[i - 31]
        for i in range(34, 344):
            r[i] = (r[i - 31] + r[i - 3]) & 0xFFFFFFFF
        pos = [344]

        def nxt():
            v = (r[pos[0] - 31] + r[pos[0] - 3]) & 0xFFFFFFFF
            r.append(v)
            pos[0] += 1
            return v >> 1
        for _ in range(310):
            nxt()
        p = list(range(N))
        for i in range(N - 1, 0, -1):
            j = nxt() % (i + 1)
            p[i], p[j] = p[j], p[i]
        return p
    return None


def main():
    mans = fetch()
    print("manifests: %d" % len(mans))
    if not mans:
        return
    orders = [m["order"] for m in mans]
    N = len(orders[0])
    print("N=%d  chunk_size=%s delay_ms=%s wav_size=%s total=%s"
          % (N, mans[0].get("chunk_size"), mans[0].get("delay_ms"),
             mans[0].get("wav_size"), mans[0].get("total")))
    print("session_ids distinct: %d/%d" % (len({m['session_id'] for m in mans}), len(mans)))
    print("transfer_ids distinct: %d/%d" % (len({m['transfer_id'] for m in mans}), len(mans)))

    # A. is any order equal to any other?
    same = 0
    for i in range(len(orders)):
        for j in range(i + 1, len(orders)):
            if orders[i] == orders[j]:
                same += 1
    print("identical order pairs: %d" % same)

    # B. do all orders share a prefix?
    pref = 0
    for k in range(N):
        if len({o[k] for o in orders}) == 1:
            pref += 1
        else:
            break
    print("shared prefix length across all samples: %d" % pref)

    # C. test seed against generators, for the pcap order and every sampled order
    tgt = [331, 433, 442, 78, 217, 200, 292, 141, 167, 222, 159, 6]
    print("\n--- seed 0x%08X vs generators (target prefix %s) ---" % (SEED, tgt))
    for name in [g[0] for g in gens(SEED, N)]:
        p = build(name, SEED, N)
        if p is None:
            print("  %-16s SKIP" % name); continue
        mm = sum(1 for a, b in zip(p, tgt) if a == b)
        hit = 0
        for o in orders:
            if p[:20] == o[:20]:
                hit += 1
        print("  %-16s prefix=%s  match_vs_pcap=%d/12  match_vs_samples=%d/%d"
              % (name, p[:12], mm, hit, len(orders)))

    # D. per-position statistics: is order[N-1] biased? (classic FY last-element)
    print("\n--- position statistics over %d sampled orders ---" % len(orders))
    for k in (0, 1, 2, N // 2, N - 2, N - 1):
        col = [o[k] for o in orders]
        print("  pos %3d: min %3d max %3d mean %.1f distinct %d"
              % (k, min(col), max(col), sum(col) / len(col), len(set(col))))

    # E. is the last element of each order uniform?  FY leaves a fingerprint
    last = [o[-1] for o in orders]
    print("  last-element histogram (should be ~uniform 0..%d): %s" % (N - 1, sorted(set(last))[:20]))
    print("  last < N/2 fraction: %.3f" % (sum(1 for x in last if x < N / 2) / len(last)))

    # F. seed-derived IDs?
    print("\n--- ids vs seed ---")
    sid = mans[0]["session_id"]; tid = mans[0]["transfer_id"]
    print("  first session_id=%r transfer_id=%r" % (sid, tid))
    for m in mans[:5]:
        print("    %s  %s" % (m["session_id"], m["transfer_id"]))


if __name__ == "__main__":
    main()
