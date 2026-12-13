#!/usr/bin/env python3
"""env.py -- treat |D| (and others) as a NOISE CARRIER: extract the short-time
power envelope and turn it back into an audio signal.

Rationale: lead measured D=L-R to be near-Gaussian noise (kurt 6.03, entropy
saturated, zlib 0.98).  A white-noise carrier whose VARIANCE is modulated is a
standard hiding channel: the noise itself looks perfectly random, but its
envelope carries the message.  Nothing we ran before looked at the envelope of
the *noise* as a signal; we only looked at D itself (low-pass) and at the
envelope of the HF band of S.

For every view (L,R,S,D) and every block length N (8/48/480 samples ->
6000/1000/100 Hz envelope rate) we write a 16 kHz mono WAV so faster-whisper
and spectral analysis can consume it directly.
"""
import numpy as np, wave, os

SR = 48000
SRC = "out2.wav"

with wave.open(SRC, "rb") as w:
    n = w.getnframes()
    raw = w.readframes(n)
a = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.int32)
L = a[:, 0]
R = a[:, 1]
S = ((L + R) // 2)
D = ((L - R) // 2)
views = [("L", L), ("R", R), ("S", S), ("D", D)]


def wr(path, y, sr):
    y = np.asarray(y, dtype=np.float64)
    m = np.abs(y).max()
    if m > 0:
        y = y / m * 0.9
    y16 = np.clip(y * 32767.0, -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(y16.tobytes())
    return len(y16)


def envelope(x, N, mode):
    nb = len(x) // N
    blk = x[:nb * N].reshape(nb, N).astype(np.float64)
    if mode == "rms":
        e = np.sqrt((blk * blk).mean(axis=1))
    elif mode == "abs":
        e = np.abs(blk).mean(axis=1)
    elif mode == "var":
        e = blk.var(axis=1)
    elif mode == "zcr":
        s = np.signbit(blk).astype(np.int8)
        e = (np.diff(s, axis=1) != 0).mean(axis=1) * N
    elif mode == "maxabs":
        e = np.abs(blk).max(axis=1)
    return e


print("=" * 78)
print("envelope extraction: 4 views x 5 modes x 4 block sizes")
print("=" * 78)
made = []
for vname, x in views:
    for mode in ("rms", "abs", "var", "zcr"):
        for N in (8, 48, 480, 4800):
            e = envelope(x, N, mode)
            if mode == "var":
                e = np.sqrt(np.maximum(e, 0))
            fs = SR / N
            # resample to 16 kHz (linear); if fs > 16k, decimate by interp
            n_out = int(len(e) * 16000.0 / fs)
            t_in = np.arange(len(e)) / fs
            t_out = np.arange(n_out) / 16000.0
            y = np.interp(t_out, t_in, e)
            y = y - y.mean()
            p = "env_%s_%s_%d.wav" % (vname, mode, N)
            nl = wr(p, y, 16000)
            made.append((p, len(e), fs, nl, float(y.std())))
            print("  %-22s blocks=%-7d fs=%-7.1f outlen=%-7d sd=%.4f" %
                  (p, len(e), fs, nl, y.std()))

print("\n" + "=" * 78)
print("quick statistic: does the envelope look like a signal (not iid noise)?")
print("=" * 78)
for vname, x in views:
    for N in (48, 480):
        e = envelope(x, N, "rms")
        e = e - e.mean()
        # lag-1 autocorrelation of the envelope: iid sampling noise -> ~0
        ac1 = float(np.corrcoef(e[:-1], e[1:])[0, 1])
        ac10 = float(np.corrcoef(e[:-10], e[10:])[0, 1])
        # spectral flatness
        F = np.abs(np.fft.rfft(e * np.hanning(len(e))))
        P = F ** 2 + 1e-30
        gm = np.exp(np.log(P).mean())
        am = P.mean()
        flat = gm / am
        print("  %s N=%-4d fs=%6.1f  ac1=%+.4f  ac10=%+.4f  flatness=%.5f" %
              (vname, N, SR / N, ac1, ac10, flat))

print("\nwrote %d envelope wavs" % len(made))
