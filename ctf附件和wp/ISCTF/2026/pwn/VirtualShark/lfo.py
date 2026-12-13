#!/usr/bin/env python3
# lfo.py -- attack the <100Hz band (59% of energy) + HF bursts + HTTP paths + export variants
import numpy as np, pickle, re, collections, json, os

W = '/home/zerotwo/isctf4/vs/'
raw = open(W+'out2.wav','rb').read()
assert raw[:4] == b'RIFF'
pcm = np.frombuffer(raw[44:], dtype='<i2').reshape(-1,2).astype(np.float64)
L = pcm[:,0]; R = pcm[:,1]
S = (L+R)/2.0
D = (L-R)/2.0
N = len(S)
print("frames", N, "dur", N/48000.0)

# ---- decimate by 240 (boxcar) -> 200 Hz envelope/lowband ----
DEC = 240
n = (N//DEC)*DEC
envS = S[:n].reshape(-1,DEC).mean(axis=1)
envD = D[:n].reshape(-1,DEC).mean(axis=1)
envL = L[:n].reshape(-1,DEC).mean(axis=1)
envR = R[:n].reshape(-1,DEC).mean(axis=1)
print("env len", len(envS), "-> 200 Hz over", len(envS)/200.0, "s")

def spec(v, rate, tag):
    v = v - v.mean()
    F = np.abs(np.fft.rfft(v*np.hanning(len(v))))
    fr = np.fft.rfftfreq(len(v), 1.0/rate)
    m = (fr>=0.2)&(fr<=100)
    Fm=F[m]; frm=fr[m]
    idx=np.argsort(Fm)[-12:][::-1]
    print(f"--- {tag} lowband spectrum top peaks (0.2-100Hz) ---")
    for i in idx:
        print(f"   {frm[i]:8.3f} Hz  amp {Fm[i]:14.1f}")
    print(f"--- {tag} band energies ---")
    tot=np.sum(Fm**2)+1e-30
    for lo,hi in [(0.2,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20),(20,30),(30,45),(45,60),(60,80),(80,100)]:
        mm=(frm>=lo)&(frm<hi)
        print(f"   {lo:5.1f}-{hi:5.1f} Hz  {100*np.sum(Fm[mm]**2)/tot:7.3f}%")

for nm,v in [("S",envS),("D",envD),("L",envL),("R",envR)]:
    spec(v, 200.0, nm)

# ---- is the lowband a discrete-level (data) signal? ----
print("\n=== lowband value quantisation ===")
for nm,v in [("S",envS),("D",envD)]:
    vv = v - v.mean()
    sd = vv.std()
    print(f" {nm}: mean {v.mean():9.3f} sd {sd:9.3f} min {v.min():9.1f} max {v.max():9.1f}")
    for q in [1,2,4,8,16,32,64,128]:
        u = np.unique(np.round(vv/(sd/q)).astype(np.int64))
        print(f"    {q:4d} levels -> distinct {len(u):6d} (ideal {q})")
    # zero-crossing of demeaned
    zc = np.sum((vv[:-1]<0)&(vv[1:]>=0))
    print(f"    zero crossings {zc} = {zc/(len(vv)/200.0):.2f}/s")
    # run lengths of sign
    s = vv>0
    ch = np.flatnonzero(s[1:]!=s[:-1])
    rl = np.diff(np.concatenate(([0],ch+1,[len(s)])))
    print(f"    sign runs {len(rl)} median {np.median(rl):.0f} max {rl.max()}")

# ---- HF burst positions (8.1-16.5 kHz), 10ms windows ----
print("\n=== HF (8.1-16kHz) burst analysis ===")
win = 480  # 10 ms
nw = N//win
Z = S[:nw*win].reshape(nw,win)
F = np.abs(np.fft.rfft(Z*np.hanning(win), axis=1))
fr = np.fft.rfftfreq(win, 1/48000.0)
mm = (fr>=8100)&(fr<=16000)
hf = np.sqrt((F[:,mm]**2).sum(axis=1))
print(f"windows {nw}, hf rms p50 {np.percentile(hf,50):.1f} p90 {np.percentile(hf,90):.1f} p99 {np.percentile(hf,99):.1f} max {hf.max():.1f}")
thr = np.percentile(hf,95)
act = hf>thr
print(f"thr {thr:.1f} active {act.sum()}/{nw} = {100*act.sum()/nw:.2f}%")
# bursts
edges = np.flatnonzero(np.diff(np.concatenate(([0],act.astype(int),[0]))))
starts = edges[0::2]; ends = edges[1::2]; lens = ends-starts
print(f"bursts {len(starts)} len p50 {np.median(lens):.0f} max {lens.max()}")
print("first 40 burst (start_win, len_win) ->", list(zip(starts[:40].tolist(), lens[:40].tolist())))
gaps = np.diff(starts)
print(f"gaps p50 {np.median(gaps):.0f} p10 {np.percentile(gaps,10):.0f} p90 {np.percentile(gaps,90):.0f}")
print("gap histogram (top 12):", collections.Counter(gaps.tolist()).most_common(12))

# ---- HTTP paths ----
print("\n=== all HTTP request lines ===")
d = pickle.load(open(W+'_chunks.pkl','rb'))
c = pickle.load(open(W+'_conns.pkl','rb'))
paths = collections.Counter(); methods = collections.Counter(); vers = collections.Counter()
for item in c:
    key, c2s, sbuf = item[0], item[1], item[2]
    m = re.match(rb'(?:.*?\r\n)?([A-Z]{3,7}) (\S+) (HTTP/[\d.]+)', c2s, re.S)
    for mm2 in re.finditer(rb'([A-Z]{3,7}) (\S+) (HTTP/[\d.]+)', c2s):
        methods[mm2.group(1)] += 1
        p = mm2.group(2).decode('latin1')
        p = re.sub(r'/\d+$','/<id>',p)
        paths[p] += 1
        vers[mm2.group(3)] += 1
print("methods:", dict(methods))
print("versions:", dict(vers))
for k,v in paths.most_common(20): print(f"  {v:5d}  {k}")

# ---- export listening variants (16k mono) ----
def wr(path, x, rate=16000):
    x = np.clip(x, -32768, 32767).astype('<i2').tobytes()
    hdr = b'RIFF' + (36+len(x)).to_bytes(4,'little') + b'WAVEfmt ' + (16).to_bytes(4,'little') + \
          (1).to_bytes(2,'little') + (1).to_bytes(2,'little') + rate.to_bytes(4,'little') + \
          (rate*2).to_bytes(4,'little') + (2).to_bytes(2,'little') + (16).to_bytes(2,'little') + \
          b'data' + len(x).to_bytes(4,'little')
    open(path,'wb').write(hdr+x)

def dec3(x):
    k=(len(x)//3)*3
    return x[:k].reshape(-1,3).mean(axis=1)

# a) plain S at 16k
wr(W+'v_S.wav', dec3(S))
# b) reversed S at 16k
wr(W+'v_S_rev.wav', dec3(S)[::-1])
# c) lowband only (envS) upsampled to 16k
e = np.interp(np.linspace(0,len(envS)-1,int(len(envS)*80)), np.arange(len(envS)), envS)
wr(W+'v_lowband.wav', np.clip(e,-32768,32767))
# d) highpass: S minus lowband
lo_full = np.interp(np.arange(N), np.arange(len(envS))*DEC, envS)
hp = S - lo_full
wr(W+'v_S_hp200.wav', dec3(hp))
# e) D at 16k
wr(W+'v_D.wav', dec3(D))
# f) HF band 8.1-16k shifted down by 8.1k -> 0-8k (decimate to 16k afterwards)
X = np.fft.rfft(S); f = np.fft.rfftfreq(N, 1/48000.0)
X2 = np.zeros_like(X); mm2=(f>=8100)&(f<=16000); X2[mm2]=X[mm2]
hf_sig = np.fft.irfft(X2, n=N)
# shift: multiply by exp(-j2pi*8100*t) in time domain then decimate
t = np.arange(N)/48000.0
hf_shift = np.real(hf_sig*np.exp(-2j*np.pi*8100*t))*1.0
wr(W+'v_HFshift.wav', dec3(hf_shift))
print("\nexported v_S / v_S_rev / v_lowband / v_S_hp200 / v_D / v_HFshift")
for fn in ['v_S.wav','v_S_rev.wav','v_lowband.wav','v_S_hp200.wav','v_D.wav','v_HFshift.wav']:
    print(f"  {fn} {os.path.getsize(W+fn)}")
