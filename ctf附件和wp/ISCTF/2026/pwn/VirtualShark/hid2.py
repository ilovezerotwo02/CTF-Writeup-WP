#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# hid2.py -- separate the hidden track: L,R assumed = A +/- k*B  =>  B = (L-R) - alpha*S
# then test B for morse / DTMF / speech-likeness, and export cleaned audio.
import numpy as np, struct, zlib, os
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

def write_png(path, img):
    img = np.ascontiguousarray(img.astype(np.uint8))
    if img.ndim == 2: img = np.stack([img]*3, axis=2)
    h, w = img.shape[:2]
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.float64); R = raw[1::2].astype(np.float64)
n = L.shape[0]; FS = 48000
P("frames", n)
S = (L + R) / 2.0
D = (L - R)
P("rms L %.1f R %.1f S %.1f D %.1f" % tuple(np.sqrt(np.mean(v*v)) for v in (L, R, S, D)))

# optimal leakage removal: B = D - alpha*S
alpha = float(np.dot(D, S) / np.dot(S, S))
B = D - alpha * S
P("leakage alpha = %.6f ; rms(D) %.1f -> rms(B) %.1f" % (alpha, np.sqrt(np.mean(D*D)), np.sqrt(np.mean(B*B))))
P("corr(S,B) = %.6f" % (np.dot(S, B)/ (np.sqrt(np.dot(S,S)*np.dot(B,B)))))
P("corr(L,R) = %.6f" % (np.dot(L, R)/(np.sqrt(np.dot(L,L)*np.dot(R,R)))))

# ---- speech-likeness of B: harmonicity + formant-ish band ratios, per 1s ----
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1.0/FS)
    X[(f < lo) | (f > hi)] = 0.0
    return np.fft.irfft(X, len(x))

P("\n=== band energy share of B (Welch, 65536-pt, 40 segs) ===")
bands = [(0,100),(100,200),(200,400),(400,800),(800,1600),(1600,3200),(3200,4800),(4800,6400),(6400,8000)]
seg = 65536
w = np.hanning(seg)
acc = np.zeros(seg//2+1); cnt = 0
starts = np.linspace(0, n-seg, 40).astype(int)
for s0 in starts:
    X = np.fft.rfft(B[s0:s0+seg]*w); acc += (X.real**2 + X.imag**2); cnt += 1
acc /= cnt; fr = np.fft.rfftfreq(seg, 1.0/FS)
tot = acc.sum()
for lo, hi in bands:
    m = (fr >= lo) & (fr < hi)
    P("  B %5d-%5d Hz : %6.2f%%" % (lo, hi, 100.0*acc[m].sum()/tot))

# ---- instantaneous freq of B for FSK ----
def instfreq(x, fs, lo, hi):
    y = bp(x, lo, hi)
    N = len(y); X = np.fft.fft(y); h = np.zeros(N)
    h[0] = 1; h[N//2] = 1; h[1:N//2] = 2
    a = np.fft.ifft(X*h)
    return np.diff(np.unwrap(np.angle(a)))/(2*np.pi)*fs, np.abs(a)

DEC = 4; FSD = FS//DEC
yb = bp(B, 150, 3000)[::DEC]
fi, env = instfreq(yb, FSD, 150, 3000)
P("\n=== B inst-freq (12kHz, 150-3000Hz) ===")
m = env[:-1] > 0.10*env.max()
P("active %d/%d = %.2f%%" % (int(m.sum()), m.size, 100.0*m.sum()/m.size))
P("freq p05/25/50/75/95 = %.1f %.1f %.1f %.1f %.1f" % tuple(np.percentile(fi[m], [5,25,50,75,95])))

# ---- DTMF test on B and S ----
DTMF = {'1':(697,1209),'2':(697,1336),'3':(697,1477),'4':(770,1209),'5':(770,1336),'6':(770,1477),
        '7':(852,1209),'8':(852,1336),'9':(852,1477),'*':(941,1209),'0':(941,1336),'#':(941,1477)}
def dtmf_scan(x, name, win=480, hop=240, thr=0.35):
    segs = []
    for s0 in range(0, len(x)-win, hop):
        f = np.fft.rfftfreq(win, 1.0/FS); X = np.abs(np.fft.rfft(x[s0:s0+win]*np.hanning(win)))
        tot = X.sum() + 1e-9
        best = None
        for ch, (f1, f2) in DTMF.items():
            i1 = np.argmin(np.abs(f-f1)); i2 = np.argmin(np.abs(f-f2))
            p = X[max(0,i1-1):i1+2].max() + X[max(0,i2-1):i2+2].max()
            if best is None or p > best[1]: best = (ch, p)
        segs.append(best[0] if best[1]/tot > thr else '.')
    s = "".join(segs)
    # compress runs
    comp = []; prev = None; cn = 0
    for c in s:
        if c == prev: cn += 1
        else:
            if prev is not None: comp.append((prev, cn))
            prev = c; cn = 1
    comp.append((prev, cn))
    P("\n=== DTMF %s: raw len %d ; runs: %s" % (name, len(s), comp[:60]))
    return s
dtmf_scan(B, "B")
dtmf_scan(S, "S")

# ---- morse / OOK test ----
def ook_scan(x, name):
    hop = 240  # 5 ms
    e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, len(x)-hop, hop)])
    P("\n=== OOK %s: %d windows (5ms) ===" % (name, e.size))
    P("  e p50 %.1f p90 %.1f p99 %.1f max %.1f" % (np.percentile(e,50), np.percentile(e,90), np.percentile(e,99), e.max()))
    # demodulate as if AM-modulated carrier: use band 200-1600 energy
    xb = bp(x, 200, 1600)
    e2 = np.array([np.sqrt(np.mean(xb[i:i+hop]**2)) for i in range(0, len(xb)-hop, hop)])
    for q in (0.3, 0.5, 0.7):
        thr = np.percentile(e2, 100*q)
        b = (e2 > thr).astype(np.int8)
        chg = np.where(np.diff(b) != 0)[0] + 1
        runs = np.diff(np.concatenate(([0], chg, [len(b)])))
        vals, cts = np.unique(runs, return_counts=True)
        top = np.argsort(cts)[::-1][:8]
        P("  q=%.1f thr=%.0f : runs %d, top lens %s" % (q, thr, len(runs),
          ", ".join("%d:%d" % (vals[t], cts[t]) for t in sorted(top))))
ook_scan(B, "B")
ook_scan(S, "S")

# ---- export cleaned B ----
bn = B / (np.max(np.abs(B)) + 1e-9)
pcm48 = (bn * 32767 * 0.95).astype('<i2')
def wav16k_multi(path, pcm, decim=3):
    # simple box decimation 48k->16k keeping mono
    m = (pcm[:len(pcm)//decim*decim].astype(np.float64).reshape(-1, decim)).mean(axis=1)
    p16 = (m).astype('<i2')
    data = p16.tobytes()
    hdr = b'RIFF' + struct.pack('<I', 36+len(data)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16,1,1,16000,32000,2,16) + b'data' + struct.pack('<I', len(data))
    open(path, 'wb').write(hdr + data)
    return len(p16)
def wav48(path, pcm):
    data = pcm.tobytes()
    hdr = b'RIFF' + struct.pack('<I', 36+len(data)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16,1,1,48000,96000,2,16) + b'data' + struct.pack('<I', len(data))
    open(path,'wb').write(hdr+data)

P("\nwrote B_clean48.wav samples", len(pcm48))
wav48(VS + "/B_clean48.wav", pcm48)
P("wrote B_clean16k.wav samples", wav16k_multi(VS + "/B_clean16k.wav", pcm48))

# ---- spectrogram of cleaned B, 0-6000 Hz, full 192 s ----
NW, HOPW = 2048, 1024
win = np.hanning(NW)
frames = []
for s0 in range(0, n-NW, HOPW):
    X = np.fft.rfft(B[s0:s0+NW]*win)
    frames.append(np.abs(X))
F = np.array(frames).T   # (bins, time)
fr = np.fft.rfftfreq(NW, 1.0/FS)
keep = fr <= 6000
F = F[keep]
F = 20*np.log10(F + 1e-6)
F = np.clip((F - np.percentile(F, 20)) / (np.percentile(F, 99.5) - np.percentile(F, 20) + 1e-9), 0, 1)
img = (F*255).astype(np.uint8)[::-1]
# scale width to 3000 px
tw = 3000
idx = np.linspace(0, img.shape[1]-1, tw).astype(int)
img2 = img[:, idx]
write_png(VS + "/IMG_B_6k.png", img2)
P("wrote IMG_B_6k.png", img2.shape)

open(VS + "/_hid2.txt", "w").write("\n".join(out))
print("done")
