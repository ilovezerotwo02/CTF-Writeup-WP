#!/usr/bin/env python3
"""dtmf.py -- DTMF / MFSK / SSTV analysis of out2.wav + fine spectrograms.

Sections
  A. fine spectrograms 300-2000 Hz for L / R / S / D  (raw dB and per-bin normalised)
  B. DTMF decoder  : 8 Goertzel filters, 20 ms window / 10 ms hop
                     decision = both groups have a max > 6x frame median, offset < 3.5 %,
                     duration >= 40 ms ; maps to 0-9 * # A-D
  C. MFSK / single-group tone sequence : 8 high + 4 low tones, 3 bit / symbol
  D. SSTV probe : 1900 Hz leader / 1200 Hz break / 1500-2300 Hz sweep, row-period search
No pillow available -> hand-rolled PNG writer.
"""
import struct, zlib, sys
import numpy as np

SR = 48000
WAV = "/home/zerotwo/isctf4/vs/out2.wav"
OUT = "/home/zerotwo/isctf4/vs/"


def write_png(path, gray, W, H):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += gray[y].tobytes()
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    open(path, "wb").write(png)
    print("  wrote %s  %dx%d" % (path.split("/")[-1], W, H))


def load():
    with open(WAV, "rb") as f:
        f.seek(44)
        pcm = np.frombuffer(f.read(), dtype="<i2")
    fr = pcm.reshape(-1, 2).astype(np.float64)
    L = fr[:, 0] - fr[:, 0].mean()
    R = fr[:, 1] - fr[:, 1].mean()
    S = (L + R) * 0.5
    D = (L - R) * 0.5
    return {"L": L, "R": R, "S": S, "D": D}


# ---------------------------------------------------------------- spectrograms
def spectrogram(sig, W=2048, hop=480, f0=300.0, f1=2000.0, H=560, chunk=1500):
    n = (len(sig) - W) // hop + 1
    win = np.hanning(W).astype(np.float32)
    bins = np.fft.rfftfreq(W, 1.0 / SR)
    sel = np.where((bins >= f0) & (bins <= f1))[0]
    nb = len(sel)
    M = np.empty((n, nb), dtype=np.float32)
    for c0 in range(0, n, chunk):
        c1 = min(c0 + chunk, n)
        idx = (np.arange(c0, c1) * hop)[:, None] + np.arange(W)[None, :]
        blk = sig[idx].astype(np.float32) * win
        A = np.abs(np.fft.rfft(blk, axis=1))[:, sel]
        M[c0:c1] = A
    return M, bins[sel], n


def to_img(M, H, perbin=False, db_floor=-70.0):
    m = M.astype(np.float64)
    if perbin:
        mu = m.mean(axis=0, keepdims=True)
        m = m / (mu + 1e-9)
    else:
        m = m / (m.max() + 1e-9)
    d = 20.0 * np.log10(m + 1e-12)
    if not perbin:
        d = np.maximum(d, db_floor)
        d = (d - db_floor) / (0.0 - db_floor)
    else:
        d = np.clip(d, -20.0, 20.0)
        d = (d + 20.0) / 40.0
    img = (np.clip(d, 0, 1) * 255).astype(np.uint8)
    nb, n = img.shape[1], img.shape[0]
    yi = (np.linspace(0, nb - 1, H)).astype(np.int64)
    up = img[:, yi]                    # (n, H) freq ascending -> column
    return np.ascontiguousarray(up.T[::-1, :])   # low freq at bottom


# ---------------------------------------------------------------- Goertzel
def goertzel_power(frames, freqs):
    """frames: (n, W) float32 ; returns (n, len(freqs)) power."""
    n, W = frames.shape
    out = np.empty((n, len(freqs)), dtype=np.float64)
    for k, f in enumerate(freqs):
        w = 2.0 * np.pi * f / SR
        c = 2.0 * np.cos(w)
        s1 = np.zeros(n, dtype=np.float64)
        s2 = np.zeros(n, dtype=np.float64)
        for i in range(W):
            x = frames[:, i].astype(np.float64)
            s0 = x + c * s1 - s2
            s2 = s1
            s1 = s0
        out[:, k] = s1 * s1 + s2 * s2 - c * s1 * s2
    return out


DTMF_LO = [697.0, 770.0, 852.0, 941.0]
DTMF_HI = [1209.0, 1336.0, 1477.0, 1633.0]
KEYPAD = [["1", "2", "3", "A"], ["4", "5", "6", "B"],
          ["7", "8", "9", "C"], ["*", "0", "#", "D"]]


def decode_dtmf(sig, name, W=960, hop=480):
    n = (len(sig) - W) // hop + 1
    frames = np.empty((n, W), dtype=np.float32)
    for j in range(n):
        frames[j] = sig[j * hop:j * hop + W]
    P = goertzel_power(frames, DTMF_LO + DTMF_HI)   # (n, 8)
    med = np.median(P, axis=1, keepdims=True) + 1e-12
    Plo, Phi = P[:, :4], P[:, 4:]
    ilo, ihi = Plo.argmax(axis=1), Phi.argmax(axis=1)
    vlo, vhi = Plo.max(axis=1), Phi.max(axis=1)
    ratio = P / med
    rlo = ratio[:, :4].max(axis=1)
    rhi = ratio[:, 4:].max(axis=1)
    # frequency offset check: Goertzel has no frequency estimate, so verify with
    # a second pass at +-3.5 % — a real DTMF tone peaks exactly at nominal.
    ok_freq = np.ones(n, dtype=bool)
    for j in np.where((rlo > 6) & (rhi > 6))[0][:4000]:
        fr = frames[j:j + 1]
        best = None
        for k in range(4):
            f = DTMF_LO[k]
            p = [goertzel_power(fr, [f * m])[0, 0] for m in (0.965, 1.0, 1.035)]
            if best is None or p[1] > best:
                best = p[1]
            if not (p[1] >= p[0] and p[1] >= p[2]):
                ok_freq[j] = False
                break
    det = (rlo > 6) & (rhi > 6) & ok_freq
    # merge runs >= 40 ms (4 frames of 10 ms hop)
    syms = []
    j = 0
    while j < n:
        if not det[j]:
            j += 1
            continue
        s = j
        while j < n and det[j] and KEYPAD[ilo[j]][ihi[j]] == KEYPAD[ilo[s]][ihi[s]]:
            j += 1
        if (j - s) * hop / SR >= 0.040:
            syms.append((KEYPAD[ilo[s]][ihi[s]], s, j - s))
    txt = "".join(x[0] for x in syms)
    print("  [%s] DTMF frames=%d  both-group>6x median: %d (%.2f%%)  after freq-check: %d"
          % (name, n, int(((rlo > 6) & (rhi > 6)).sum()),
             100.0 * ((rlo > 6) & (rhi > 6)).sum() / n, int(det.sum())))
    print("       symbols(>=40ms)=%d  digits=%r" % (len(syms), txt[:200]))
    if syms:
        print("       first 8 events: %s" % [(a, b, c) for a, b, c in syms[:8]])
    return syms, P, ilo, ihi


# ---------------------------------------------------------------- MFSK
def decode_mfsk(sig, name, group, W=960, hop=480):
    freqs = DTMF_HI if group == "hi" else DTMF_LO
    n = (len(sig) - W) // hop + 1
    frames = np.empty((n, W), dtype=np.float32)
    for j in range(n):
        frames[j] = sig[j * hop:j * hop + W]
    P = goertzel_power(frames, freqs)
    med = np.median(P, axis=1, keepdims=True) + 1e-12
    idx = P.argmax(axis=1)
    strength = P.max(axis=1) / med[:, 0]
    for thr in (3.0, 6.0):
        ok = strength > thr
        bits = np.zeros(n * 3, dtype=np.uint8)
        b3 = ((idx[:, None] >> np.array([2, 1, 0])[None, :]) & 1).astype(np.uint8)
        bits[:] = b3.reshape(-1)
        nb = len(bits) // 8
        for bo, pol in ((0, 0), (1, 0), (0, 1), (1, 1)):
            bb = bits[:nb * 8].reshape(nb, 8)
            if pol:
                bb = bb ^ 1
            if bo == 0:
                val = (bb * (1 << np.arange(7, -1, -1))).sum(axis=1)
            else:
                val = (bb * (1 << np.arange(0, 8))).sum(axis=1)
            buf = bytes(val.astype(np.uint8))
            pr = sum(1 for c in buf[:400] if 32 <= c < 127)
            for mg in (b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG"):
                if mg in buf:
                    print("       !!! MFSK %s thr=%.1f bo=%d pol=%d MAGIC %r at %d"
                          % (group, thr, bo, pol, mg, buf.find(mg)))
        print("  [%s] MFSK group=%s thr=%.1f  active %d/%d (%.1f%%)  symbol hist %s"
              % (name, group, thr, int(ok.sum()), n, 100.0 * ok.mean(),
                 np.bincount(idx[ok], minlength=len(freqs)).tolist()))


# ---------------------------------------------------------------- SSTV probe
def sstv_probe(sig, name):
    W = 2048
    hop = 480
    n = (len(sig) - W) // hop + 1
    win = np.hanning(W).astype(np.float32)
    bins = np.fft.rfftfreq(W, 1.0 / SR)
    tones = {1900: None, 1200: None, 1500: None, 2300: None}
    res = {}
    for t in tones:
        k = np.argmin(np.abs(bins - t))
        res[t] = k
    acc = {t: np.empty(n) for t in tones}
    domf = np.empty(n)
    sel = np.where((bins >= 1000) & (bins <= 2500))[0]
    for c0 in range(0, n, 2000):
        c1 = min(c0 + 2000, n)
        idx = (np.arange(c0, c1) * hop)[:, None] + np.arange(W)[None, :]
        A = np.abs(np.fft.rfft(sig[idx].astype(np.float32) * win, axis=1))
        for t, k in res.items():
            lo = max(0, k - 2); hi = min(A.shape[1], k + 3)
            acc[t][c0:c1] = A[:, lo:hi].max(axis=1)
        domf[c0:c1] = bins[sel][np.argmax(A[:, sel], axis=1)]
    tot = np.empty(n)
    for c0 in range(0, n, 2000):
        c1 = min(c0 + 2000, n)
        idx = (np.arange(c0, c1) * hop)[:, None] + np.arange(W)[None, :]
        A = np.abs(np.fft.rfft(sig[idx].astype(np.float32) * win, axis=1))
        tot[c0:c1] = A.mean(axis=1) + 1e-12
    for t in tones:
        r = acc[t] / tot
        print("  [%s] SSTV %4dHz tone: present(>3x mean) %.2f%%   max ratio %.2f"
              % (name, t, 100.0 * (r > 3 * r.mean()).mean(), r.max()))
    # row-period search on dominant frequency sequence
    z = domf - domf.mean()
    F = np.fft.rfft(z, 8192)
    ac = np.fft.irfft(F * np.conj(F))
    ac = ac / (ac[0] + 1e-12)
    fr = np.fft.rfftfreq(8192, hop / SR)
    top = []
    lag_lo, lag_hi = 30, 4000      # 0.3 s .. 40 s
    for lag in np.argsort(ac[lag_lo:lag_hi])[::-1][:5] + lag_lo:
        top.append((int(lag), round(float(lag * hop / SR), 3), round(float(ac[lag]), 4)))
    print("  [%s] SSTV domf range %.0f..%.0f Hz  row-period candidates (lag,sec,ac): %s"
          % (name, domf.min(), domf.max(), top))
    del fr


# ---------------------------------------------------------------- main
def main():
    sig = load()
    print("loaded: %d samples @ %d Hz (%.2f s)" % (len(sig["L"]), SR, len(sig["L"]) / SR))

    print("\n=== A. fine spectrograms 300-2000 Hz ===")
    for name in ("L", "R", "S", "D"):
        M, fbins, n = spectrogram(sig[name])
        print("  [%s] frames=%d  bins=%d (%.2f..%.2f Hz)" % (name, n, len(fbins), fbins[0], fbins[-1]))
        img = to_img(M, 560, perbin=False)
        write_png(OUT + "SP_%s_300_2000.png" % name, img, img.shape[1], img.shape[0])
        img = to_img(M, 560, perbin=True)
        write_png(OUT + "SP_%s_300_2000_perbin.png" % name, img, img.shape[1], img.shape[0])
        if name == "D":
            Mz, _, nz = spectrogram(sig["D"][:SR * 20], W=1024, hop=240)
            img = to_img(Mz, 700, perbin=True)
            write_png(OUT + "SP_D_0_20s_zoom.png", img, img.shape[1], img.shape[0])
            Mz, _, _ = spectrogram(sig["S"][:SR * 20], W=1024, hop=240)
            img = to_img(Mz, 700, perbin=True)
            write_png(OUT + "SP_S_0_20s_zoom.png", img, img.shape[1], img.shape[0])

    print("\n=== B. DTMF decoder ===")
    for name in ("D", "S", "L", "R"):
        decode_dtmf(sig[name], name)

    print("\n=== C. MFSK / single-group tone sequence ===")
    for name in ("D", "S", "L", "R"):
        for g in ("hi", "lo"):
            decode_mfsk(sig[name], name, g)

    print("\n=== D. SSTV probe ===")
    for name in ("D", "S", "L", "R"):
        sstv_probe(sig[name], name)

    print("\ndone.")


if __name__ == "__main__":
    main()
