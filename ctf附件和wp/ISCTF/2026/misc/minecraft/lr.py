import sys, os, struct, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\lr.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

def load_stereo(path):
    w = wave.open(path, "rb")
    nch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    b = w.readframes(n); w.close()
    P("wav: ch=%d sw=%d sr=%d n=%d" % (nch, sw, sr, n))
    if sw == 2:
        a = np.frombuffer(b, dtype="<i2").astype(np.float64)
    elif sw == 4:
        a = np.frombuffer(b, dtype="<i4").astype(np.float64)
    else:
        raise SystemExit("unsupported sw %d" % sw)
    if nch == 2:
        a = a.reshape(-1, 2)
        return sr, a[:, 0], a[:, 1]
    return sr, a, a

def band_env(sig, sr, f0, bw=12.0, hop_s=0.004, nfft=8192):
    hop = int(round(sr * hop_s))
    half = int(round(bw / 2))
    win = np.hanning(nfft)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo, hi = f0 - half, f0 + half
    sel = (freqs >= lo) & (freqs <= hi)
    if sel.sum() == 0:
        return np.zeros(0), hop
    out = []
    for i in range(0, len(sig) - nfft, hop):
        seg = sig[i:i+nfft] * win
        sp = np.abs(np.fft.rfft(seg)) ** 2
        out.append(sp[sel].sum())
    return np.array(out), hop

def runs(env, thr, min_len=1):
    on = env > thr
    res = []
    i = 0
    while i < len(on):
        j = i
        while j < len(on) and on[j] == on[i]:
            j += 1
        if j - i >= min_len:
            res.append((bool(on[i]), i, j, j - i))
        i = j
    return res

def summarize(name, sig, sr, f0=613.7, bw=12.0):
    env, hop = band_env(sig, sr, f0, bw)
    if len(env) == 0:
        P("%s: empty" % name); return None
    # Otsu
    hist, edges = np.histogram(env, bins=256)
    centers = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); s = (hist * centers).sum()
    wB = np.cumsum(hist); mB = np.cumsum(hist * centers)
    wF = tot - wB; mF = (s - mB)
    with np.errstate(divide="ignore", invalid="ignore"):
        var = (wB * wF) * ((mB / wB - mF / wF) ** 2)
    var = np.nan_to_num(var)
    thr = centers[int(np.argmax(var))]
    rs = runs(env, thr)
    ons = [r[3] for r in rs if r[0]]
    offs = [r[3] for r in rs if not r[0]]
    P("\n--- %s  f0=%.1f bw=%.1f  thr=%.2f  hop=%.4fs  runs=%d" % (name, f0, bw, thr, hop/sr, len(rs)))
    P("  ON  len hist:", np.bincount(ons)[:80].tolist() if ons else [])
    P("  OFF len hist:", np.bincount(offs)[:80].tolist() if offs else [])
    return env, thr, hop, rs

def decode(rs, hop, sr, dot_s=0.09):
    # 转 (dur_seconds, is_on)
    seq = [(r[3] * hop / sr, r[0]) for r in rs]
    # 找基准：最小 on 长度
    ons = sorted([d for d, o in seq if o])
    if not ons: return ""
    unit = ons[0]
    chars = []
    cur = ""
    gap = 0.0
    for d, o in seq:
        if o:
            if gap > 0:
                if gap > unit * 5.0 and cur:
                    chars.append(cur); cur = ""
                elif gap > unit * 2.2 and cur:
                    chars.append(cur); cur = ""
            n = max(1, int(round(d / unit)))
            cur += "." if n == 1 else ("-" if n == 3 else ("-" * 0 if n == 2 else "-"))
            gap = 0.0
        else:
            gap += d
    if cur: chars.append(cur)
    return "".join(chars)

MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H',
 '..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P',
 '--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X',
 '-.--':'Y','--..':'Z','-----':'0','.----':'1','..---':'2','...--':'3','....-':'4',
 '.....':'5','-....':'6','--...':'7','---..':'8','----.':'9'}

WAV = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav"
sr, L, R = load_stereo(WAV)
P("L rms %.1f  R rms %.1f" % (np.sqrt((L**2).mean()), np.sqrt((R**2).mean())))
# 检查两声道是否完全相同
diff = L - R
P("max|L-R| = %.1f   rms(L-R)=%.1f" % (np.abs(diff).max(), np.sqrt((diff**2).mean())))
P("identical?", np.array_equal(L, R))

for name, sig in (("LEFT", L), ("RIGHT", R), ("MID", (L+R)/2), ("SIDE", (L-R)/2), ("DIFF", diff)):
    r = summarize(name, sig, sr)
    if r is None: continue
    env, thr, hop, rs = r
    m = decode(rs, hop, sr)
    P("  MORSE(%s): %s" % (name, m))
    txt = "".join(MORSE.get(g, "?") for g in m.split("/") if g)
    P("  TEXT (%s): %s" % (name, txt))
OUT.close()
print("done")
