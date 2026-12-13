#!/usr/bin/env python3
"""lffsk.py -- is the dominant LOW-FREQUENCY component an FSK carrier?

Facts that motivate this and that were never connected:
  * 72.63% of the file's energy is below 100 Hz.  A real pop song has almost
    none there, so this band is not "the song" -- it is something ADDED.
  * Its spectral lines sit on EXACT multiples of 6 Hz: 48, 54, 60, 66, 72,
    90, 96 Hz.  A pure drone would put energy in ONE line.  Energy in MANY
    6 Hz-spaced lines is the fingerprint of a carrier that HOPS between them.
  * instant-frequency analysis was only ever run on 150-2500 Hz.  The LF band
    was never measured.

Test: analytic signal of the 30-120 Hz band -> instantaneous frequency ->
histogram.  FSK => discrete modes at 6 Hz spacing.  Drone => smooth.
Also renders a high-time-resolution LF spectrogram to see band switching.
"""
import wave, numpy as np, zlib, struct

WAV = "out2.wav"


def write_png(path, gray, width, height):
    gray = np.ascontiguousarray(gray, dtype=np.uint8)
    raw = b"".join(b"\x00" + gray[y].tobytes() for y in range(height))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    open(path, "wb").write(png)


w = wave.open(WAV, "rb")
n = w.getnframes()
raw = w.readframes(n)
a = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.float64)
L, R = a[:, 0], a[:, 1]
S = (L + R) / 2
SR = 48000
print("frames=%d  sr=%d" % (len(S), SR))

# decimate 48k -> 2k (factor 24) to work on the LF band cleanly
fac = 24
Lr = SR // fac  # 2000 Hz
m = len(S) // fac * fac
Sl = S[:m].reshape(-1, fac).mean(axis=1)
print("decimated to %d Hz, %d samples" % (Lr, len(Sl)))

# FFT-based bandpass 30-120 Hz via masking
F = np.fft.rfft(Sl)
freqs = np.fft.rfftfreq(len(Sl), 1.0 / Lr)
mask = (freqs >= 30) & (freqs <= 120)
F2 = np.zeros_like(F)
F2[mask] = F[mask]
band = np.fft.irfft(F2, n=len(Sl))
print("band rms=%.3f (input rms=%.3f)" % (np.sqrt((band**2).mean()), np.sqrt((Sl**2).mean())))

# analytic signal via Hilbert (FFT method)
N = len(band)
FB = np.fft.fft(band)
h = np.zeros(N)
if N % 2 == 0:
    h[0] = h[N // 2] = 1
    h[1:N // 2] = 2
else:
    h[0] = 1
    h[1:(N + 1) // 2] = 2
ana = np.fft.ifft(FB * h)
amp = np.abs(ana)
phase = np.unwrap(np.angle(ana))
inst = np.diff(phase) * Lr / (2 * np.pi)

# weight by amplitude so silent stretches don't dominate
wgt = amp[1:]
ok = wgt > (np.percentile(wgt, 40))
iv = inst[ok]
ww = wgt[ok]
print("\ninst-freq samples kept: %d / %d" % (len(iv), len(inst)))
print("  min=%.2f max=%.2f mean=%.2f sd=%.2f" % (iv.min(), iv.max(), iv.mean(), iv.std()))
print("  percentiles p1/p5/25/50/75/95/99 = %s" %
      np.percentile(iv, [1, 5, 25, 50, 75, 95, 99]).round(2).tolist())

# unweighted histogram at 1 Hz resolution over 26..126
hist, edges = np.histogram(iv, bins=100, range=(26, 126))
wsum, _ = np.histogram(iv, bins=100, range=(26, 126), weights=ww)
print("\n=== inst-freq histogram, 1 Hz bins (plain / amplitude-weighted) ===")
for i in range(100):
    c = int(edges[i])
    bar = "#" * int(60 * hist[i] / max(hist.max(), 1))
    star = " <== 6Hz-multiple" if c % 6 == 0 else ""
    print("  %4d Hz  n=%7d  w=%12.0f |%-60s|%s" % (c, hist[i], wsum[i], bar, star))

# how much mass lands on 6Hz multiples vs elsewhere
mult = np.abs(iv - np.round(iv / 6.0) * 6.0) < 0.75
print("\nfraction of inst-freq within +-0.75Hz of a 6Hz multiple: %.4f" % mult.mean())
base = (1.5 / 6.0)
print("if uniform over the band the same measure would be %.4f  (ratio %.2f)"
      % (base, mult.mean() / base))

# peaks in the histogram
top = np.argsort(hist)[::-1][:12]
print("\ntop histogram peaks:")
for t in top:
    print("   %4d Hz  n=%7d" % (int(edges[t]), hist[t]))
gaps = np.diff(np.sort(edges[top][:6]))
print("   gaps between top6 peaks: %s" % gaps.round(1).tolist())

# --- time-frequency map of the LF band ---
NFFT, HOP = 2000, 200  # 1 s window, 0.1 s hop at 2kHz
frames = (len(Sl) - NFFT) // HOP
print("\n=== LF band time-frequency map: %d frames, 1s window, 0.1s hop ===" % frames)
win = np.hanning(NFFT)
bins = np.fft.rfftfreq(NFFT, 1.0 / Lr)
sel = (bins >= 30) & (bins <= 120)
img = np.zeros((int(sel.sum()), frames), dtype=np.float64)
for i in range(frames):
    seg = Sl[i * HOP:i * HOP + NFFT] * win
    sp = np.abs(np.fft.rfft(seg))[sel]
    img[:, i] = sp
img = 20 * np.log10(img + 1e-9)
img = (img - img.min()) / (img.max() - img.min()) * 255
write_png("LF_map.png", img.astype(np.uint8), frames, img.shape[0])
print("wrote LF_map.png (%dx%d)" % (frames, img.shape[0]))

# per-frame dominant bin
dom = 30 + np.argmax(img, axis=0)
vals, cnts = np.unique(dom, return_counts=True)
print("\nper-frame dominant LF bin (0.1 s frames): distinct=%d" % len(vals))
for v, c in sorted(zip(vals, cnts), key=lambda x: -x[1])[:15]:
    print("   %4d Hz : %5d frames (%.1f%%)" % (v, c, 100.0 * c / frames))

# check: is the LF component identical in every 8000-sample period?
P = 8000
nb = len(S) // P
print("\n=== 8000-sample periodicity of the LF drone ===")
print("periods: %d" % nb)
seg = S[:nb * P].reshape(nb, P)
segm = seg.mean(axis=0)
resid = seg - segm
print("template rms=%.1f  residual rms=%.1f  explained=%.2f%%" %
      (segm.std(), resid.std(), 100.0 * (1 - resid.var() / seg.var())))

# low-pass the periods first, then compare
lowp = np.convolve(segm, np.ones(97) / 97, mode="same")
seg_lp = np.array([np.convolve(seg[i], np.ones(97) / 97, mode="same") for i in range(0, min(nb, 200))])
ref = seg_lp.mean(axis=0)
# per-period: correlation with template and sign
cc = np.array([np.corrcoef(seg_lp[i], ref)[0, 1] for i in range(len(seg_lp))])
print("per-period corr with LF template (first 200 periods): "
      "mean=%.4f sd=%.4f min=%.4f max=%.4f" %
      (cc.mean(), cc.std(), cc.min(), cc.max()))
print("hist of corr (10 bins over [-1,1]): %s" % np.histogram(cc, bins=10, range=(-1, 1))[0].tolist())
