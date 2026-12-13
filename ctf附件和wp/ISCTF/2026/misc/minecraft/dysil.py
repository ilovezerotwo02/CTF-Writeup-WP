import sys, wave, struct, re
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\dysil.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def load(path):
    w = wave.open(path, "rb")
    ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n); w.close()
    if sw == 2:
        a = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    elif sw == 4:
        a = np.frombuffer(raw, dtype="<i4").astype(np.float64)
    else:
        raise SystemExit("sw=%d" % sw)
    if ch > 1:
        a = a[:len(a)//ch*ch].reshape(-1, ch)
    else:
        a = a.reshape(-1, 1)
    return a, sr

for name, path in (("dy", r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav"),
                   ("ham", r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")):
    a, sr = load(path)
    P("=" * 70)
    P("%s  shape=%s sr=%d dur=%.3fs" % (name, a.shape, sr, a.shape[0]/sr))
    mono = a.mean(axis=1)
    # 0.1 s blocks: rms + max abs + unique count
    blk = int(0.1*sr)
    nb = len(mono)//blk
    P("  blocks=%d (0.1s each); scanning for near-silence blocks" % nb)
    quiet = []
    for i in range(nb):
        seg = mono[i*blk:(i+1)*blk]
        rms = float(np.sqrt((seg**2).mean()))
        mx = float(np.abs(seg).max())
        if rms < 1.0:
            quiet.append((i, rms, mx))
    P("  quiet blocks (rms<1.0): %d" % len(quiet))
    if quiet:
        # compress contiguous
        runs = []
        s = quiet[0][0]; prev = s
        for i, rms, mx in quiet[1:]:
            if i == prev + 1:
                prev = i
            else:
                runs.append((s, prev)); s = i; prev = i
        runs.append((s, prev))
        P("  quiet runs (t0..t1 s, dur, maxrms, maxabs):")
        for s0, s1 in runs:
            segruns = [(q[1], q[2]) for q in quiet if s0 <= q[0] <= s1]
            mr = max(x[0] for x in segruns); ma = max(x[1] for x in segruns)
            P("    %.1f..%.1f  dur=%.1f  maxrms=%.6f maxabs=%.3f" %
              (s0*0.1, (s1+1)*0.1, (s1-s0+1)*0.1, mr, ma))
    # global LSB stats per channel
    for ci in range(a.shape[1]):
        ch = a[:, ci].astype(np.int64)
        lsb = (ch & 1)
        P("  ch%d LSB ones ratio = %.6f  (n=%d)" % (ci, float(lsb.mean()), len(lsb)))
    # LSB byte extraction on last 30 s (dy) / whole (ham)
    t0 = 160.0 if name == "dy" else 0.0
    i0 = int(t0*sr)
    seg = a[i0:, 0].astype(np.int64)
    bits = (seg & 1).astype(np.uint8)
    nby = len(bits)//8
    if nby >= 16:
        b = np.packbits(bits[:nby*8]).tobytes()
        P("  LSB-extract from t=%.1fs: %d bytes" % (t0, len(b)))
        P("    first64: %r" % b[:64])
        pr = re.findall(rb"[\x20-\x7e]{4,}", b)
        P("    printable runs: %r" % (pr[:20],))
        for kw in (b"ISCTF", b"flag", b"Part", b"Your_Own"):
            P("    kw %-10s %d" % (kw.decode(), b.count(kw)))
OUT.close()
