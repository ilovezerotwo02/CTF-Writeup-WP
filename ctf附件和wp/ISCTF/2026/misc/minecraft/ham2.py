import sys, os, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

B = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"

def load(p):
    w = wave.open(p, 'rb')
    sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(d, dtype='<i2').astype(np.float32)
    elif sw == 1:
        a = np.frombuffer(d, dtype=np.uint8).astype(np.float32) - 128
    elif sw == 4:
        a = np.frombuffer(d, dtype='<i4').astype(np.float32)
    else:
        raise SystemExit("sw " + str(sw))
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    w.close()
    return a, sr

def stft_mag(a, nfft=2048, hop=512):
    n = 1 + (len(a) - nfft) // hop
    win = np.hanning(nfft).astype(np.float32)
    out = np.empty((n, nfft // 2 + 1), dtype=np.float32)
    for i in range(n):
        seg = a[i * hop: i * hop + nfft] * win
        out[i] = np.abs(np.fft.rfft(seg))[: nfft // 2 + 1]
    return out

def otsu(x):
    x = x.astype(np.float64)
    lo, hi = x.min(), x.max()
    if hi <= lo:
        return lo
    t = lo
    best, bv = -1, lo
    for k in range(1, 64):
        th = lo + (hi - lo) * k / 64.0
        a = x[x <= th]; b = x[x > th]
        if len(a) < 2 or len(b) < 2:
            continue
        v = len(a) * len(b) * (a.mean() - b.mean()) ** 2
        if v > best:
            best, bv = v, th
    return bv

def runs_of(bits):
    r = []
    cur = bits[0]; ln = 1
    for b in bits[1:]:
        if b == cur:
            ln += 1
        else:
            r.append((cur, ln)); cur = b; ln = 1
    r.append((cur, ln))
    return r

def morse_score(env, hop_s, minrun=2):
    th = otsu(env)
    bits = (env > th).astype(np.int8)
    r = runs_of(bits)
    on = [l for s, l in r if s == 1 and l >= minrun]
    if len(on) < 20:
        return None
    on = np.array(on, dtype=np.float64)
    d10, d50, d90 = np.percentile(on, [10, 50, 90])
    if d50 <= 0:
        return None
    ratio = d90 / max(d10, 1e-9)
    contrast = (np.percentile(env, 95) - np.percentile(env, 5)) / max(np.percentile(env, 50), 1e-9)
    dt = d10 * hop_s
    return dict(n_on=len(on), d10=d10 * hop_s, d50=d50 * hop_s, d90=d90 * hop_s,
                ratio=ratio, contrast=contrast)

def analyze(path, tag):
    a, sr = load(path)
    print("=" * 78)
    print(tag, "sr", sr, "len_s", round(len(a) / sr, 2))
    M = stft_mag(a)
    freqs = np.fft.rfftfreq(2048, 1.0 / sr)
    hop_s = 512.0 / sr
    print("frames", M.shape[0], "bin_hz", round(freqs[1], 3), "hop_s", round(hop_s, 5))

    # ---- 1) 主峰轨迹 (60-8000Hz) ----
    lo = int(60 / freqs[1]); hi = int(8000 / freqs[1])
    sub = M[:, lo:hi]
    peak_idx = sub.argmax(1) + lo
    peak_f = freqs[peak_idx]
    print("\n[peak track] 60-8000Hz")
    h, edges = np.histogram(peak_f, bins=80, range=(0, 8000))
    top = np.argsort(h)[::-1][:12]
    for i in sorted(top):
        print(f"   {edges[i]:7.1f}-{edges[i+1]:7.1f} Hz : {h[i]:6d} frames")

    # ---- 2) 全频带包络/morse 评分 ----
    cands = []
    for fb in range(3, min(len(freqs) - 1, int(15000 / freqs[1]))):
        env = M[:, fb].astype(np.float64)
        k = 3
        if len(env) > k:
            env = np.convolve(env, np.ones(k) / k, mode="same")
        s = morse_score(env, hop_s)
        if s and s["ratio"] < 6.0 and s["n_on"] >= 25:
            s["f"] = freqs[fb]
            cands.append(s)
    cands.sort(key=lambda s: -s["contrast"])
    print("\n[morse-like candidates] top 15 by contrast")
    for s in cands[:15]:
        print(f"   f={s['f']:8.1f}Hz  n_on={s['n_on']:5d}  d10={s['d10']*1000:6.1f}ms d50={s['d50']*1000:6.1f}ms "
              f"d90={s['d90']*1000:6.1f}ms  r={s['ratio']:5.2f}  contrast={s['contrast']:8.2f}")
    print("candidates total:", len(cands))

    # ---- 3) 高频段能量 (8k-20k) 每 1kHz ----
    print("\n[band rms] 500Hz 步长")
    for f0 in range(500, 20000, 1000):
        b0 = int(f0 / freqs[1]); b1 = int((f0 + 500) / freqs[1])
        if b1 >= M.shape[1]:
            break
        print(f"   {f0:5d}-{f0+500:5d} Hz rms={np.sqrt((M[:, b0:b1]**2).mean()):10.3f}")

if __name__ == "__main__":
    analyze(os.path.join(B, "ham.wav"), "ham.ogg (宇宙声音)")
    analyze(os.path.join(B, "dy.wav"), "dystopia.ogg (对照,已知摩斯)")
