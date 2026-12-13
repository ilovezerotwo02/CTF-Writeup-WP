#!/usr/bin/env python3
"""splitper.py -- where exactly is the machine-added content?

Nobody has separated the file into "the part that is exactly 8000-sample
periodic" and "everything else".  Lead measured that a fixed 8000-sample
template explains 9.83% of S's variance (10.6x the random null), then
dropped the thread because the template OOK decode failed.

But the split itself is the informative step:
  * if the NON-periodic part is the whole song and the periodic part is a
    separate, isolated machine signal -> the periodic part is the carrier,
    and it can be analysed in isolation (every previous test analysed the MIX,
    which is why the carrier was 40 dB under the music).
  * if the periodic part is ordinary bass -> no carrier, and the audio is a
    decoy.

We also regress each block on the template: block_i ~ a_i*tmpl + b_i.
a_i / b_i / residual-energy per block are 1152-value sequences that have
never been looked at.

Outputs: per_part.wav (template repeated), aper_part.wav (residual), and ASR
of both.
"""
import wave, numpy as np

WAV = "out2.wav"


def readwav(p):
    w = wave.open(p, "rb")
    n = w.getnframes()
    a = np.frombuffer(w.readframes(n), dtype="<i2").reshape(-1, 2).astype(np.float64)
    return a


def writewav(p, x, sr=48000):
    x = np.clip(x, -32768, 32767).astype("<i2")
    w = wave.open(p, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(x.tobytes())
    w.close()


a = readwav(WAV)
L, R = a[:, 0], a[:, 1]
S = (L + R) / 2
N = len(S)
P = 8000
nb = N // P
rem = N - nb * P
print("N=%d  P=%d  blocks=%d  remainder=%d" % (N, P, nb, rem))

seg = S[:nb * P].reshape(nb, P)
tmpl = seg.mean(axis=0)
tmpl_e = (tmpl ** 2).sum()
print("\n=== template (mean of %d blocks of %d samples) ===" % (nb, P))
print("  template rms=%.3f   per-sample sd across blocks=%.3f" %
      (np.sqrt((tmpl ** 2).mean()), seg.std()))
tot_var = seg.var()
print("  total var=%.1f  explained by template=%.2f%%" %
      (tot_var, 100.0 * (1 - (seg - tmpl).var() / tot_var)))

# spectrum of the template itself (it is one 8000-sample record)
T = np.abs(np.fft.rfft(tmpl))
fr = np.fft.rfftfreq(P, 1.0 / 48000)
print("\n=== template spectrum: top 20 harmonics (6 Hz grid) ===")
idx = np.argsort(T)[::-1][:20]
for i in sorted(idx):
    print("   k=%3d  %8.2f Hz  mag=%14.6e  (%.2f%% of biggest)" %
          (i, fr[i], T[i], 100.0 * T[i] / T.max()))
print("  template DC = %.4f  (k=0 excluded from above if 0)" % T[0])
# how much of the template energy is *below* 100 Hz
mask_low = fr < 100
print("  template energy <100Hz = %.2f%%  <8kHz = %.2f%%" %
      (100.0 * (T[mask_low] ** 2).sum() / (T ** 2).sum(),
       100.0 * (T[fr < 8000] ** 2).sum() / (T ** 2).sum()))

# --- per-block regression on the template ---
tc = tmpl - tmpl.mean()
tt = (tc ** 2).sum()
sc = seg - seg.mean(axis=1, keepdims=True)
A = (sc * tc).sum(axis=1) / tt          # best gain
B = seg.mean(axis=1) - A * tmpl.mean()  # offset
model = A[:, None] * tmpl[None, :] + B[:, None]
resid = seg - model
print("\n=== per-block fit  block_i ~ a_i*template + b_i ===")
for name, v in (("a_i", A), ("b_i", B)):
    print("  %s: min=%.4f max=%.4f mean=%.4f sd=%.4f  |  p5/p50/p95 = %s" %
          (name, v.min(), v.max(), v.mean(), v.std(),
           np.percentile(v, [5, 50, 95]).round(4).tolist()))
ev = 1 - resid.var(axis=1) / seg.var(axis=1)
print("  per-block explained fraction: min=%.4f max=%.4f mean=%.4f sd=%.4f" %
      (ev.min(), ev.max(), ev.mean(), ev.std()))
print("  hist of explained (10 bins 0..1): %s" %
      np.histogram(ev, bins=10, range=(0, 1))[0].tolist())
h, e = np.histogram(A, bins=20)
print("  a_i histogram (20 bins %.3f..%.3f): %s" % (A.min(), A.max(), h.tolist()))

# --- how much total energy lives in the periodic part ---
per = np.tile(tmpl, nb)
aper = (seg - tmpl[None, :]).reshape(-1)
print("\n=== energy split ===")
print("  periodic part rms=%.2f   aperiodic part rms=%.2f   full rms=%.2f" %
      (np.sqrt((per ** 2).mean()), np.sqrt((aper ** 2).mean()),
       np.sqrt((seg ** 2).mean())))

# --- write both halves back as stereo wavs, keeping the other channel ---
perm = np.tile(tmpl, nb)
aprm = seg - tmpl[None, :]
perm = np.concatenate([perm, S[nb * P:]])
aprm = np.concatenate([aprm.reshape(-1), S[nb * P:]])
print("  per_part len=%d  aper_part len=%d" % (len(perm), len(aprm)))
writewav("per_part.wav", np.stack([perm, perm], axis=1))
writewav("aper_part.wav", np.stack([aprm, aprm], axis=1))

# --- ASR both halves ---
def to16k(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 2:
        x = x.mean(axis=1)
    x = x / 32768.0
    n_out = int(len(x) * 16000 / 48000)
    return np.interp(np.arange(n_out) * (48000 / 16000.0), np.arange(len(x)), x).astype(np.float32)


try:
    from faster_whisper import WhisperModel
    print("\n=== ASR ===")
    m = WhisperModel("small", device="cpu", compute_type="int8",
                     download_root="/home/zerotwo/models")
    for f, x in (("per_part.wav", perm), ("aper_part.wav", aprm)):
        au = to16k(x)
        for lang in (None, "zh"):
            segs, info = m.transcribe(au, beam_size=5, language=lang,
                                      vad_filter=False,
                                      condition_on_previous_text=False)
            txt = " | ".join("[%.1f-%.1f] %s" % (s.start, s.end, s.text.strip())
                             for s in segs)
            print("\n--- %s lang=%s p=%.2f ---" % (f, lang, info.language_probability))
            print(txt[:3000])
except Exception as ex:
    print("\nASR unavailable: %r" % (ex,))
