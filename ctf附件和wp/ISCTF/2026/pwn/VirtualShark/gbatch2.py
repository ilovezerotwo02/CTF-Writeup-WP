#!/usr/bin/env python3
"""gbatch2.py -- isolate the additive overlay instead of listening to the mix.

Rationale.  R is almost perfectly predictable from L (corr 0.889, lag-0 peak,
R = 0.97*L + short filter).  D = L-R therefore still contains the whole song's
side signal, which is what buried every previous attempt: when we ASR'd
D*8 we got the song, not an overlay.

The correct carrier for "an extra voice was mixed in" is the WIENER RESIDUAL:
predict R from L with a per-frequency transfer function, subtract, and what is
left CANNOT be explained by L.  If the author added a voice to one channel (or
to the side signal), it lands here at full relative strength.

Also dumps two never-inspected byte ranges:
  * the 3456 samples past the last complete 8000-sample block (the grid tail),
  * the 11650 leading samples before the first nonzero.

Outputs: wr_resid.wav (+ x8, x32) and their ASR.
"""
import wave, numpy as np

WAV = "out2.wav"


def readwav(p):
    w = wave.open(p, "rb")
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float64)


def writewav(p, x, sr=48000):
    x = np.clip(np.clip(x, -32768, 32767), -32768, 32767).astype("<i2")
    w = wave.open(p, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(x.reshape(-1).tobytes())
    w.close()


def to16k(x):
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    m = np.abs(x).max()
    if m > 0:
        x = x / m * 0.9
    n_out = int(len(x) * 16000 / 48000)
    return np.interp(np.arange(n_out) * 3.0, np.arange(len(x)), x).astype(np.float32)


a = readwav(WAV)
L, R = a[:, 0], a[:, 1]
N = len(L)
print("N=%d" % N)

# ---------- A) Wiener residual: R | L --------------------------------------
NFFT, HOP = 4096, 2048
win = np.hanning(NFFT)
nf = (N - NFFT) // HOP + 1
print("A) Wiener R|L : %d frames of %d (hop %d)" % (nf, NFFT, HOP))

SL = np.zeros(NFFT // 2 + 1, dtype=complex)
SR = np.zeros_like(SL)
SLR = np.zeros_like(SL)
bufL = np.zeros(NFFT)
bufR = np.zeros(NFFT)
frames = []
for i in range(nf):
    s = i * HOP
    frames.append(s)
    xl = L[s:s + NFFT]
    xr = R[s:s + NFFT]
    # accumulate power/cross spectra (Welch, for the transfer function only)
    FL = np.fft.rfft(xl * win)
    FR = np.fft.rfft(xr * win)
    SL += np.abs(FL) ** 2
    SR += np.abs(FR) ** 2
    SLR += FL * np.conj(FR)
eps = 1e-9
H = SLR / (SL + eps)          # H = E[L R*] / E[|L|^2]
print("   |H| mean=%.4f  min=%.4f  max=%.4f" % (np.abs(H).mean(), np.abs(H).min(), np.abs(H).max()))

# apply with overlap-add
resid = np.zeros(N)
norm = np.zeros(N)
Lpred = np.zeros(N)
for i in range(nf):
    s = i * HOP
    xl = L[s:s + NFFT]
    xr = R[s:s + NFFT]
    FL = np.fft.rfft(xl * win)
    lp = np.fft.irfft(FL * H, n=NFFT)
    resid[s:s + NFFT] += (xr - lp) * win
    Lpred[s:s + NFFT] += lp * win
    norm[s:s + NFFT] += win ** 2
norm[norm < 1e-6] = 1.0
resid /= norm
Lpred /= norm
print("   R rms=%.2f  predicted rms=%.2f  residual rms=%.2f  (%.1f%% of R)" %
      (np.sqrt((R ** 2).mean()), np.sqrt((Lpred ** 2).mean()),
       np.sqrt((resid ** 2).mean()), 100 * np.sqrt((resid ** 2).mean()) / np.sqrt((R ** 2).mean())))
print("   corr(resid, L)=%.5f   corr(resid, R)=%.5f" %
      (np.corrcoef(resid, L)[0, 1], np.corrcoef(resid, R)[0, 1]))

# reverse direction too: L | R
H2 = np.conj(SLR) / (SR + eps)
resid2 = np.zeros(N)
norm2 = np.zeros(N)
for i in range(nf):
    s = i * HOP
    xr = R[s:s + NFFT]
    xl = L[s:s + NFFT]
    FR = np.fft.rfft(xr * win)
    rp = np.fft.irfft(FR * H2, n=NFFT)
    resid2[s:s + NFFT] += (xl - rp) * win
    norm2[s:s + NFFT] += win ** 2
norm2[norm2 < 1e-6] = 1.0
resid2 /= norm2
print("B) L|R residual rms=%.2f (%.1f%% of L)" %
      (np.sqrt((resid2 ** 2).mean()), 100 * np.sqrt((resid2 ** 2).mean()) / np.sqrt((L ** 2).mean())))

for name, sig in (("wr_resid", resid), ("wl_resid", resid2)):
    for g, tag in ((1, ""), (8, "_x8"), (32, "_x32")):
        fn = "%s%s.wav" % (name, tag)
        writewav(fn, np.clip(sig * g, -32768, 32767))
        print("   wrote %s" % fn)

# ---------- D) grid tail + leading region ----------------------------------
print("\nD) byte ranges that are outside every grid we computed")
P = 8000
nb = N // P
tail = a[nb * P:, :]
print("   tail frames=%d (=%d bytes after the last full 8000-block)" % (len(tail), len(tail) * 4))
print("   tail L first20=%s" % tail[:20, 0].tolist())
print("   tail R first20=%s" % tail[:20, 1].tolist())
print("   tail nonzero L=%d R=%d" % (int((tail[:, 0] != 0).sum()), int((tail[:, 1] != 0).sum())))
tb = tail.astype("<i2").tobytes()
print("   tail ascii>=6 : %s" % [s.decode("latin1") for s in __import__("re").findall(rb"[\x20-\x7e]{6,}", tb)][:10])
print("   tail sha over bytes: %s" % __import__("hashlib").md5(tb).hexdigest())

head = a[:11650, :]
print("   head frames=%d  all-zero=%s" % (len(head), bool((head == 0).all())))
print("   head ascii>=6 : %s" % [s.decode("latin1") for s in __import__("re").findall(rb"[\x20-\x7e]{6,}", head.astype("<i2").tobytes())][:10])

# ---------- E) near-silence micro channel ---------------------------------
print("\nE) near-silence micro channel: frames with |L|<=1 and |R|<=1")
m = (np.abs(L) <= 1) & (np.abs(R) <= 1)
idx = np.flatnonzero(m)
print("   frames=%d (%.4f%%)" % (len(idx), 100.0 * len(idx) / N))
pairs = {}
for v in (-1, 0, 1):
    for u in (-1, 0, 1):
        pairs[(v, u)] = int(((L[m] == v) & (R[m] == u)).sum())
print("   (L,R) counts: %s" % {str(k): v for k, v in pairs.items()})
print("   L values in set: %s ; R values: %s" % (np.unique(L[m]).tolist(), np.unique(R[m]).tolist()))
# if this were a bit channel, L and R would not be symmetric
tot = len(idx)
print("   sign(L-R) among these: +1=%d  -1=%d  0=%d" %
      (int((L[m] - R[m] > 0).sum()), int((L[m] - R[m] < 0).sum()), int((L[m] - R[m] == 0).sum())))

# ---------- ASR -----------------------------------------------------------
try:
    from faster_whisper import WhisperModel
    print("\n=== ASR of Wiener residuals ===")
    m2 = WhisperModel("small", device="cpu", compute_type="int8", download_root="/home/zerotwo/models")
    for fn in ("wr_resid_x8.wav", "wr_resid_x32.wav", "wl_resid_x8.wav"):
        w = wave.open(fn, "rb")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
        au = to16k(x)
        for lang in ("zh", "en"):
            segs, info = m2.transcribe(au, beam_size=5, language=lang, vad_filter=False,
                                      condition_on_previous_text=False)
            out = " | ".join("[%.1f-%.1f] %s" % (s.start, s.end, s.text.strip()) for s in segs)
            print("\n--- %s lang=%s p=%.2f ---" % (fn, lang, info.language_probability))
            print(out[:2500])
except Exception as ex:
    print("\nASR unavailable: %r" % (ex,))
