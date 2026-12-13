import sys, os, wave, numpy as np, base64, string
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\recheck.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def load(path):
    w = wave.open(path, "rb"); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); sr = w.getframerate(); w.close()
    a = np.frombuffer(d, dtype="<i2").astype(np.float64)
    if ch == 2:
        a = a[:len(a)//2*2].reshape(-1, 2).mean(axis=1)
    return a, sr

def band_env(sig, sr, f0, bw=12.0, hop_s=0.004, nfft=8192):
    hop = max(1, int(hop_s * sr)); win = nfft
    n = (len(sig) - win) // hop + 1
    if n <= 0: return np.zeros(0), hop_s
    w = np.hanning(win)
    y = np.fft.rfft(sig[:n*hop][None, :].repeat(1, 0)[0] * 0 if False else sig, nfft) if False else None
    # 逐帧
    env = np.empty(n)
    freqs = np.fft.rfftfreq(nfft, 1.0/sr)
    mask = (freqs >= f0 - bw/2) & (freqs <= f0 + bw/2)
    for i in range(n):
        seg = sig[i*hop:i*hop+win]
        if len(seg) < win: break
        sp = np.abs(np.fft.rfft(seg * w))
        env[i] = sp[mask].sum()
    return env[:n], hop_s

def otsu(x):
    h, edges = np.histogram(x, bins=256)
    h = h.astype(np.float64); total = h.sum()
    if total == 0: return 0.0
    p = h / total
    om = np.cumsum(p); mu = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
    mu_t = mu[-1]
    denom = om * (1 - om)
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mu_t * om - mu) ** 2 / denom
    sb = np.nan_to_num(sb)
    k = int(np.argmax(sb))
    return (edges[k] + edges[k+1]) / 2

MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H',
'..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q',
'.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z',
'-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7',
'---..':'8','----.':'9','/':'/'}

def decode(runs, dot, tot_gap_ratio=3.0):
    """runs: list of (is_on, dur). 用 dot 做单位切分"""
    out = []
    for is_on, dur in runs:
        n = dur / dot
        if is_on:
            if n < 2: out.append('.')
            elif n < 5: out.append('-')
            else: out.append('?')
        else:
            if n < 2: pass                    # 符号内
            elif n < 5: out.append(' ')       # 字符间（用空格占位）
            else: out.append('/')             # 词间
    # 合并：符号序列 -> 字符
    s = "".join(out)
    groups = s.split(' ') if ' ' in s else [s]
    res = []
    for g in groups:
        for part in g.split('/'):
            if part and all(c in '.-' for c in part):
                res.append(MORSE.get(part, '?'))
            elif part == '':
                res.append('/')
    return "".join(res)

# ---------- 1. 穷举 dot 长度，找所有能解成 base32 的读法 ----------
P("=" * 70)
P("STEP 1: dot-length sweep on dystopia @613.7 Hz")
sig, sr = load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav")
env, hop = band_env(sig, sr, 613.7, bw=12.0, hop_s=0.00399, nfft=8192)
th = otsu(env)
on = env > th
runs = []
cur = on[0]; start = 0
for i in range(1, len(on)):
    if on[i] != cur:
        runs.append((bool(cur), i - start)); cur = on[i]; start = i
runs.append((bool(cur), len(on) - start))
runs = [(o, d * hop) for o, d in runs]
runs = [(o, d) for o, d in runs if d >= 0.004]
P("  threshold=%.3f  runs=%d" % (th, len(runs)))
P("  ON durations  sorted: %r" % sorted(set(round(d, 3) for o, d in runs if o))[:12])
P("  OFF durations sorted: %r" % sorted(set(round(d, 3) for o, d in runs if not o))[:14])

seen = {}
for dot in np.arange(0.040, 0.160, 0.001):
    txt = decode(runs, dot)
    core = txt.replace('/', '').replace('?', '')
    if core in seen: continue
    seen[core] = dot
    ok = None
    for pad in ("", "=", "==", "===", "====", "=====", "======"):
        try:
            d = base64.b32decode(core + pad)
            ok = d; break
        except Exception:
            pass
    printable = ok is not None and all(32 <= c < 127 for c in ok)
    if printable:
        P("  dot=%.3f  morse=%r" % (dot, txt))
        P("           b32 -> %r  <<< PRINTABLE" % ok)

P("\n  all decoded strings (dedup):")
for core, dot in sorted(seen.items(), key=lambda kv: kv[1]):
    P("    dot=%.3f  %r" % (dot, core))

# ---------- 2. 高频段 3200-16000 Hz 摩斯结构扫描 ----------
P("\n" + "=" * 70)
P("STEP 2: high-band (3200-16000 Hz) morse structure sweep")
for name in ("ham", "dy"):
    s, sr2 = load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\%s.wav" % name)
    # 降采样到 32000 Hz 保留高频
    factor = sr2 // 32000 if sr2 >= 32000 else 1
    if factor > 1:
        s2 = s[:len(s)//factor*factor].reshape(-1, factor).mean(axis=1)
        sr3 = sr2 / factor
    else:
        s2, sr3 = s, sr2
    P("  -- %s: sr=%d -> %d" % (name, sr2, sr3))
    best = []
    for f0 in range(3200, 16000, 100):
        if f0 > sr3/2 - 200: break
        e, hp = band_env(s2, sr3, f0, bw=25.0, hop_s=0.01, nfft=4096)
        if len(e) < 100: continue
        t = otsu(e)
        o = e > t
        if o.sum() == 0 or o.sum() == len(o): continue
        # 对比度
        contrast = e[o].mean() / (e[~o].mean() + 1e-9)
        # run 统计
        rr = []
        c = o[0]; st = 0
        for i in range(1, len(o)):
            if o[i] != c:
                rr.append((bool(c), (i-st)*hp)); c = o[i]; st = i
        rr.append((bool(c), (len(o)-st)*hp))
        ons = [d for k, d in rr if k]
        if len(ons) < 20: continue
        # 量化度：ON 长度是否聚成两簇
        ons_s = np.sort(ons)
        ratio = ons_s[-1] / (ons_s[0] + 1e-9)
        best.append((contrast, f0, len(rr), ratio, ons_s[0], ons_s[-1]))
    best.sort(reverse=True)
    P("     top10 by contrast:")
    for c, f0, nr, ra, lo, hi in best[:10]:
        P("       f=%6d Hz contrast=%8.2f runs=%-5d on_len ratio=%6.2f (%.3f..%.3f s)"
          % (f0, c, nr, ra, lo, hi))

OUT.close()
