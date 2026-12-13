import sys, wave, numpy as np, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\dotsweep.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def load(p):
    w = wave.open(p, "rb"); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); sr = w.getframerate(); w.close()
    a = np.frombuffer(d, dtype="<i2").astype(np.float64)
    if ch == 2: a = a[:len(a)//2*2].reshape(-1, 2).mean(axis=1)
    return a, sr

def band_env(sig, sr, f0, bw=12.0, hop_s=0.004, nfft=8192):
    hop = max(1, int(hop_s * sr)); win = nfft
    n = (len(sig) - win) // hop + 1
    freqs = np.fft.rfftfreq(nfft, 1.0/sr)
    mask = (freqs >= f0 - bw/2) & (freqs <= f0 + bw/2)
    w = np.hanning(win)
    env = np.empty(n)
    for i in range(n):
        seg = sig[i*hop:i*hop+win]
        env[i] = np.abs(np.fft.rfft(seg * w))[mask].sum()
    return env, hop_s

def otsu(x):
    h, edges = np.histogram(x, bins=256)
    p = h.astype(np.float64); p /= (p.sum() or 1)
    om = np.cumsum(p); mu = np.cumsum(p * (edges[:-1]+edges[1:])/2); mu_t = mu[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mu_t*om - mu)**2 / (om*(1-om))
    sb = np.nan_to_num(sb)
    k = int(np.argmax(sb))
    return (edges[k]+edges[k+1])/2

M = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H',
'..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q',
'.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z',
'-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7',
'---..':'8','----.':'9'}

sig, sr = load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav")
env, hop = band_env(sig, sr, 613.7, 12.0, 0.00399, 8192)
th = otsu(env)
on = env > th
runs = []
cur = bool(on[0]); st = 0
for i in range(1, len(on)):
    if bool(on[i]) != cur:
        runs.append((cur, (i-st)*hop)); cur = bool(on[i]); st = i
runs.append((cur, (len(on)-st)*hop))
runs = [(o, d) for o, d in runs if d >= 0.003]
P("runs=%d th=%.2f" % (len(runs), th))
P("ON  set: %r" % sorted(set(round(d,3) for o,d in runs if o)))
P("OFF set: %r" % sorted(set(round(d,3) for o,d in runs if not o)))

def group_decode(runs, dot):
    syms = []           # list of ('mark', '.')|('-')|(gap level)
    buf = ""
    chars = []
    for o, d in runs:
        n = d/dot
        if o:
            buf += "." if n < 2.5 else ("-" if n < 5.0 else "?")
        else:
            if n < 2.0: continue
            elif n < 4.5:
                if buf: chars.append(buf); buf = ""
            else:
                if buf: chars.append(buf); buf = ""
                chars.append("/")
    if buf: chars.append(buf)
    return "".join(M.get(c, "?") if c != "/" else "/" for c in chars)

results = {}
for dot in np.arange(0.050, 0.140, 0.0005):
    txt = group_decode(runs, dot)
    core = txt.replace("/", "")
    if not core or "?" in core: continue
    ok = None
    for pad in ("","=","==","===","====","=====","======"):
        try:
            ok = base64.b32decode(core + pad); break
        except Exception: pass
    if ok and all(32 <= c < 127 for c in ok):
        results.setdefault(ok, []).append((round(dot,4), txt))
    results.setdefault(("RAW", core), []).append((round(dot,4), txt))

P("\n=== decodable-to-printable results ===")
for k, v in results.items():
    if isinstance(k, tuple):
        continue
    P("  %r" % (k,))
    for dot, txt in v[:3]:
        P("     dot=%.4f  morse=%r" % (dot, txt))

P("\n=== distinct RAW strings (no ? and no /) ===")
seen = {}
for dot in np.arange(0.050, 0.140, 0.0005):
    txt = group_decode(runs, dot); core = txt.replace("/", "")
    if core and "?" not in core and core not in seen:
        seen[core] = round(dot, 4)
for c, d in sorted(seen.items(), key=lambda kv: kv[1]):
    P("  dot=%.4f  len=%2d  %r" % (d, len(c), c))
OUT.close()
