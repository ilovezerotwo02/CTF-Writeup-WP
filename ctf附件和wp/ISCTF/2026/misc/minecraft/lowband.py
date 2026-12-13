import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, wave

A = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"
def loadwav(p):
    w = wave.open(p, "rb")
    n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    d = np.frombuffer(w.readframes(n), dtype="<i2")
    if ch > 1: d = d.reshape(-1, ch).mean(axis=1)
    return d.astype(np.float64), sr, ch

for name in ["ham", "dy"]:
    p = os.path.join(A, name + ".wav")
    if not os.path.exists(p):
        print("missing", p); continue
    sig, sr, ch = loadwav(p)
    print(f"{name}: n={len(sig)} sr={sr} ch={ch} dur={len(sig)/sr:.2f}s rms={np.sqrt((sig**2).mean()):.1f}")

    # 低频段逐帧能量（0-1200 Hz），窗 8192，hop 2048
    nfft = 8192; hop = 2048
    win = np.hanning(nfft)
    frames = (len(sig) - nfft) // hop
    lo_bins = int(1200 * nfft / sr) + 1
    acc = np.zeros((frames, lo_bins))
    for i in range(frames):
        seg = sig[i*hop:i*hop+nfft] * win
        sp = np.abs(np.fft.rfft(seg))[:lo_bins]
        acc[i] = sp
    print(f"  low-band frames={frames} bins={lo_bins}")
    # 每帧最强峰
    peaks = acc.argmax(axis=1) * sr / nfft
    print(f"  peak freq stats: min={peaks.min():.1f} max={peaks.max():.1f} median={np.median(peaks):.1f}")
    hist, edges = np.histogram(peaks, bins=24, range=(0, 1200))
    for h, e in zip(hist, edges[:-1]):
        if h: print(f"    {e:7.1f}-{e+50:7.1f} Hz : {h} frames")
    # 低频总能量占比
    tot = np.abs(np.fft.rfft(sig * np.hanning(len(sig))))**2
    loidx = int(1200 * len(sig) / sr)
    print(f"  low(<1200Hz) energy share = {tot[:loidx].sum()/tot.sum():.6f}")
