#!/usr/bin/env python3
"""asr3.py -- transcribe the RESIDUAL / side-channel / reversed variants.

Key gap: lead's "D is Gaussian noise" verdict came from per-sample statistics
(kurtosis 6.03, entropy saturated).  But a SPEECH waveform also has kurtosis
4-6 and near-uniform low bits.  D = (L-R)/2 removes the centre-panned music and
vocals, leaving the SIDE channel - exactly where a hidden voice would be placed.
We exported r_D8_hp.wav early on and never transcribed it.

Files: D-side amplified, reversed, sped up, band-limited, and envelopes.
"""
import sys, os, wave
import numpy as np
from faster_whisper import WhisperModel

MODEL_DIR = "/home/zerotwo/models"


def load(path):
    with wave.open(path, "rb") as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if sw != 2:
        raise SystemExit("need 16-bit")
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch == 2:
        a = a.reshape(-1, 2).mean(axis=1)
    if sr != 16000:
        n_out = int(len(a) * 16000.0 / sr)
        t_in = np.arange(len(a)) / sr
        t_out = np.arange(n_out) / 16000.0
        a = np.interp(t_out, t_in, a).astype(np.float32)
    return a


FILES = []
for f in ["r_D8_hp.wav", "ex_D_x8.wav", "v_D.wav", "r_rev_D8.wav",
          "r_rev.wav", "r_speed0.5.wav", "r_speed2.wav", "r_tempo0.5.wav",
          "r_S_hp200.wav", "r_S_300_3400.wav", "r_8k_mono.wav"]:
    if os.path.exists(f):
        FILES.append(f)

print("files:", FILES, flush=True)
m = WhisperModel("small", device="cpu", compute_type="int8", download_root=MODEL_DIR)
print("model loaded", flush=True)

for f in FILES:
    a = load(f)
    print("\n" + "=" * 78, flush=True)
    print("FILE %s  dur=%.1fs  rms=%.4f peak=%.4f" % (f, len(a) / 16000.0,
                                                     float(np.sqrt((a ** 2).mean())),
                                                     float(np.abs(a).max())), flush=True)
    for lang in ("zh", "en", None):
        tag = lang or "auto"
        try:
            segs, info = m.transcribe(a, beam_size=5, language=lang,
                                      vad_filter=False,
                                      condition_on_previous_text=False)
            out = []
            for s in segs:
                out.append("[%.2f-%.2f] %s" % (s.start, s.end, s.text.strip()))
            print("--- lang=%s  (p=%.2f)  segs=%d" % (tag, info.language_probability, len(out)), flush=True)
            for line in out:
                print("   " + line, flush=True)
            joined = " ".join(o.split("] ", 1)[1] for o in out)
            for kw in ("ISCTF", "isctf", "flag", "FLAG", "{"):
                if kw in joined:
                    print("   !!!! KEYWORD %r in %s/%s" % (kw, f, tag), flush=True)
        except Exception as e:
            print("--- lang=%s ERROR %r" % (tag, e), flush=True)
print("\nDONE", flush=True)
