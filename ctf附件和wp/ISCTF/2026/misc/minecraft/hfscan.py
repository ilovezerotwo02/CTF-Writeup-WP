import sys, os, numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\hfscan.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ASSETS = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"

def load_wav(path):
    import wave
    w = wave.open(path, "rb")
    sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr

for name in ("ham", "dy", "uni"):
    path = os.path.join(ASSETS, name + ".wav")
    if not os.path.exists(path):
        P("MISSING", path); continue
    sig, sr = load_wav(path)
    P("\n===== %s : sr=%d  n=%d  dur=%.2f s =====" % (name, sr, len(sig), len(sig)/sr))

    nfft = 8192
    hop = 2048
    win = np.hanning(nfft).astype(np.float32)
    nfr = (len(sig) - nfft) // hop
    acc = np.zeros(nfft // 2 + 1, dtype=np.float64)
    cnt = 0
    # 分块累加平均功率谱
    CHUNK = 4000
    i = 0
    while i < nfr:
        j = min(i + CHUNK, nfr)
        idx = np.arange(i, j)[:, None] * hop + np.arange(nfft)[None, :]
        blk = sig[idx] * win[None, :]
        sp = np.abs(np.fft.rfft(blk, axis=1)) ** 2
        acc += sp.sum(axis=0)
        cnt += (j - i)
        i = j
    acc /= cnt
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    db = 10 * np.log10(acc + 1e-20)

    # 只看 3200 - 20000 Hz
    lo, hi = 3200.0, min(20000.0, sr / 2 - 100)
    mask = (freqs >= lo) & (freqs <= hi)
    sel_f = freqs[mask]; sel_db = db[mask]

    # 找局部极大，且比 ±200 Hz 邻域中位数高 >= 6 dB
    cands = []
    for k in range(2, len(sel_f) - 2):
        if sel_db[k] < sel_db[k-1] or sel_db[k] < sel_db[k+1]:
            continue
        n = 200.0
        lo_i = np.searchsorted(sel_f, sel_f[k] - n)
        hi_i = np.searchsorted(sel_f, sel_f[k] + n)
        if hi_i - lo_i < 5:
            continue
        med = np.median(sel_db[lo_i:hi_i])
        prom = sel_db[k] - med
        if prom >= 6.0:
            cands.append((prom, sel_f[k], sel_db[k], med))
    cands.sort(reverse=True)
    P("  band %.0f-%.0f Hz, peak candidates (prominence >= 6 dB vs +-200Hz median): %d" % (lo, hi, len(cands)))
    for prom, f, v, med in cands[:25]:
        P("    f=%9.2f Hz   level=%7.2f dB   median=%7.2f dB   prom=%6.2f dB" % (f, v, med, prom))

    # 也打印该段每 500 Hz 的最大电平，看整体形状
    P("  --- max level per 500 Hz slice ---")
    edge = lo
    while edge < hi:
        m2 = (freqs >= edge) & (freqs < edge + 500)
        if m2.any():
            P("    %6.0f-%6.0f Hz : max %7.2f dB  (bin %8.2f Hz)" % (
                edge, edge + 500, db[m2].max(), freqs[m2][np.argmax(db[m2])]))
        edge += 500

OUT.close()
