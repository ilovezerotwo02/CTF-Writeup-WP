#!/usr/bin/env python3
"""asrfull.py -- full 192 s word-level transcription, then linguistic structure.

Outputs:
  _asr_full.txt   : every word with start/end time, all 192 s, no excerpting
  _asr_lines.txt  : one line per segment, for acrostic reading
  _asr_words.txt  : unique zh words and unique en words
  _asr_acrostic.txt: first-char / last-char / pinyin-initial tests
"""
import wave, json, sys, re
import numpy as np
from faster_whisper import WhisperModel

WAV = "out2.wav"

def load16k(path):
    w = wave.open(path, "rb")
    nf = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate()
    raw = w.readframes(nf); w.close()
    dt = {1: np.uint8, 2: "<i2", 4: "<i4"}[sw]
    a = np.frombuffer(raw, dtype=dt).astype(np.float64)
    if sw == 1:
        a = (a - 128.0) / 128.0
    elif sw == 2:
        a = a / 32768.0
    else:
        a = a / 2147483648.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if sr != 16000:
        t = np.arange(int(len(a) * 16000 / sr)) * (sr / 16000.0)
        a = np.interp(t, np.arange(len(a)), a)
    return a.astype(np.float32)

print("loading audio ...", flush=True)
a = load16k(WAV)
print("samples=%d dur=%.2fs" % (len(a), len(a) / 16000), flush=True)

model = WhisperModel("small", device="cpu", compute_type="int8",
                     download_root="/home/zerotwo/models")
print("model ready", flush=True)

all_lines = []
word_rows = []
for lang in (None, "zh", "en"):
    tag = lang or "auto"
    print("\n===== lang=%s =====" % tag, flush=True)
    segs, info = model.transcribe(a, beam_size=5, language=lang,
                                  word_timestamps=True,
                                  vad_filter=False,
                                  condition_on_previous_text=False)
    print("  detected=%s p=%.2f" % (info.language, info.language_probability), flush=True)
    OUT = open("_asr_full.txt" if lang is None else "_asr_full_%s.txt" % tag, "a")
    OUT.write("# lang=%s detected=%s p=%.3f\n" % (tag, info.language,
                                                  info.language_probability))
    for s in segs:
        line = s.text.strip()
        OUT.write("[%7.2f-%7.2f] %s\n" % (s.start, s.end, line))
        print("[%7.2f-%7.2f] %s" % (s.start, s.end, line), flush=True)
        if lang is None:
            all_lines.append((s.start, s.end, line))
        for wd in (s.words or []):
            wt = wd.word.strip()
            if not wt:
                continue
            OUT.write("      %7.2f-%7.2f  %s\n" % (wd.start, wd.end, wt))
            if lang is None:
                word_rows.append((wd.start, wd.end, wt))
    OUT.close()

# ---------- line-level file: one line per segment, for acrostic ----------
with open("_asr_lines.txt", "w") as f:
    for st, en, ln in all_lines:
        f.write("%7.2f\t%7.2f\t%s\n" % (st, en, ln))

# ---------- word lists ----------
zh_words, en_words = [], []
for st, en, wt in word_rows:
    for tok in re.findall(r"[\u4e00-\u9fff]+|[A-Za-z][A-Za-z']+", wt):
        if re.match(r"[\u4e00-\u9fff]", tok):
            zh_words.append(tok)
        else:
            en_words.append(tok.lower())

with open("_asr_words.txt", "w") as f:
    f.write("=== ZH unique (%d) ===\n" % len(set(zh_words)))
    for wd, c in sorted({w: zh_words.count(w) for w in set(zh_words)}.items(),
                        key=lambda kv: -kv[1]):
        f.write("%-10s %d\n" % (wd, c))
    f.write("\n=== EN unique (%d) ===\n" % len(set(en_words)))
    for wd, c in sorted({w: en_words.count(w) for w in set(en_words)}.items(),
                        key=lambda kv: -kv[1]):
        f.write("%-16s %d\n" % (wd, c))

# ---------- acrostic / homophone tests ----------
def pinyin_initial(ch):
    """crude but deterministic pinyin initial for the characters that appear."""
    table = {
        "阿": "a", "宝": "b", "贝": "b", "白": "b", "北": "b", "不": "b", "必": "b",
        "備": "b", "保": "b", "被": "b", "別": "b", "吧": "b", "播": "b",
        "出": "c", "充": "c", "唱": "c", "場": "c", "寵": "c", "從": "c", "錯": "c",
        "的": "d", "到": "d", "大": "d", "的": "d", "都": "d", "對": "d", "打": "d",
        "而": "e", "二": "e",
        "放": "f", "飛": "f", "封": "f", "風": "f", "反": "f", "分": "f", "發": "f",
        "個": "g", "更": "g", "過": "g", "光": "g", "感": "g", "關": "g", "給": "g",
        "和": "h", "好": "h", "黑": "h", "後": "h", "護": "h", "會": "h", "換": "h",
        "機": "j", "繼": "j", "記": "j", "加": "j", "見": "j", "界": "j", "劇": "j",
        "開": "k", "看": "k", "快": "k", "可": "k", "空": "k",
        "了": "l", "來": "l", "略": "l", "離": "l", "里": "l", "亮": "l", "流": "l",
        "嗎": "m", "每": "m", "美": "m", "名": "m", "妙": "m", "喵": "m",
        "你": "n", "年": "n", "那": "n", "能": "n", "內": "n",
        "喔": "o", "哦": "o",
        "朋": "p", "跑": "p", "配": "p", "平": "p",
        "去": "q", "錢": "q", "青": "q", "起": "q", "卻": "q", "群": "q", "情": "q",
        "人": "r", "讓": "r", "認": "r", "日": "r", "容": "r",
        "是": "s", "事": "s", "誰": "s", "生": "s", "時": "s", "所": "s", "訴": "s", "算": "s",
        "他": "t", "她": "t", "天": "t", "台": "t", "太": "t", "題": "t", "團": "t", "躺": "t",
        "完": "w", "王": "w", "我": "w", "往": "w", "為": "w", "溫": "w", "唯": "w",
        "喜": "x", "小": "x", "想": "x", "新": "x", "星": "x", "心": "x", "血": "x", "像": "x",
        "一": "y", "有": "y", "要": "y", "也": "y", "夜": "y", "樣": "y", "陽": "y", "眼": "y",
        "在": "z", "這": "z", "著": "z", "站": "z", "做": "z", "真": "z", "準": "z", "字": "z",
        "長": "z", "知": "z", "終": "z", "最": "z",
    }
    return table.get(ch, "?")

acr_first, acr_last, acr_py = [], [], []
with open("_asr_acrostic.txt", "w") as f:
    f.write("idx  start    first  last   line\n")
    for i, (st, en, ln) in enumerate(all_lines):
        clean = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", ln)
        if not clean:
            continue
        fch, lch = clean[0], clean[-1]
        acr_first.append(fch)
        acr_last.append(lch)
        acr_py.append(pinyin_initial(fch))
        f.write("%3d  %7.2f  %s      %s      %s\n" % (i, st, fch, lch, ln))
    f.write("\n=== FIRST-CHAR string ===\n")
    f.write("".join(acr_first) + "\n")
    f.write("\n=== LAST-CHAR string ===\n")
    f.write("".join(acr_last) + "\n")
    f.write("\n=== FIRST-CHAR pinyin initials ===\n")
    f.write("".join(acr_py) + "\n")
    f.write("\n=== initials, upper ===\n")
    f.write("".join(acr_py).upper() + "\n")
    # every-other-line variants
    for step in (2, 3):
        for off in range(step):
            s = "".join(acr_py[off::step])
            f.write("\nstep=%d off=%d initials: %s\n" % (step, off, s))
            f.write("step=%d off=%d firsts  : %s\n" % (step, off, "".join(acr_first[off::step])))

print("\nwrote _asr_full.txt / _asr_lines.txt / _asr_words.txt / _asr_acrostic.txt")
print("segments=%d  words=%d  zh_uniq=%d  en_uniq=%d" %
      (len(all_lines), len(word_rows), len(set(zh_words)), len(set(en_words))))
