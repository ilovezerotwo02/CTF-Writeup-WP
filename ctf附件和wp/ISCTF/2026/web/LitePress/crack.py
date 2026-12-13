# -*- coding: utf-8 -*-
"""bcrypt cracker: multi-process, wordlist + mangling rules, progress to stdout."""
import sys, os, time, itertools, multiprocessing as mp

HASH = b"$2y$10$7fPgbkMZgT04ncGAPfYxUuH1Arg1o4Vk.QQJTXiFpnI5Izc8kunMG"
WL = r"C:\Users\ASUS\.cache\chrome-devtools-mcp\chrome-profile\ZxcvbnData\3\passwords.txt"

SEEDS = ["isctf", "ISCTF", "Isctf", "litepress", "LitePress", "LITEPRESS", "litePress",
         "kivvs", "Kivvs", "KIVVS", "blueshark", "BlueShark", "BLUESHARK", "blue_shark",
         "蓝鲨", "adm", "admin", "Admin", "ADMIN", "7f59bf", "adm_7f59bf", "lp", "LP",
         "litepress2026", "isctf2026", "lp2026", "LP2026", "secret", "flag", "isctf@2026",
         "LitePress2026", "litepress@2026", "LitePress@2026", "isctf_LitePress",
         "litepress_secret", "admin123", "password", "123456", "root"]
SUFFIX = ["", "1", "12", "123", "1234", "12345", "123456", "!", "!!", "@", "#", "2026", "2025",
          "2024", "0", "01", "007", "!", "1!", "123!", "@123", "@2026", "#2026", "2026!",
          "_2026", "-2026", ".2026", "@", "666", "888", "520", "1314", "admin", "pass"]
MID = ["_", "-", ".", "@", ""]


def variants(word):
    w = word
    yield w
    yield w.lower()
    yield w.upper()
    yield w.capitalize()
    for s in SUFFIX:
        yield w + s
        yield w.lower() + s
        yield w.capitalize() + s
    for m in MID:
        for s in SUFFIX[:14]:
            yield w.lower() + m + s
            yield w.capitalize() + m + s


def gen_candidates():
    seen = set()
    for s in SEEDS:
        for v in variants(s):
            if v and v not in seen:
                seen.add(v); yield v
    # wordlist head + full, with light mangling
    if os.path.exists(WL):
        with open(WL, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                w = line.strip()
                if not w or len(w) > 40 or w in seen:
                    continue
                seen.add(w)
                yield w
                for suf in ("1", "123", "!", "2026", "@2026"):
                    c = w + suf
                    if c not in seen:
                        seen.add(c); yield c
                yield w.capitalize()
                yield w.upper()


def work(word):
    import bcrypt
    try:
        if bcrypt.checkpw(word.encode("utf-8", "ignore"), HASH):
            return word
    except Exception:
        pass
    return None


def main():
    t0 = time.time()
    n = 0
    found = None
    pool = mp.Pool(processes=max(2, (os.cpu_count() or 4) - 1))
    chunk = []
    for w in gen_candidates():
        chunk.append(w)
        if len(chunk) >= 200:
            n += len(chunk)
            for r in pool.imap_unordered(work, chunk, chunksize=10):
                if r:
                    found = r
                    break
            chunk = []
            if found:
                break
            el = time.time() - t0
            sys.stdout.write("\r%d tried  %.1f h/s  %.0fs elapsed   " % (n, n / max(el, 1e-9), el))
            sys.stdout.flush()
    if chunk and not found:
        n += len(chunk)
        for r in pool.imap_unordered(work, chunk, chunksize=10):
            if r:
                found = r; break
    pool.close(); pool.join()
    print()
    if found:
        print("FOUND PASSWORD: %r" % found)
        with open("cracked.txt", "w", encoding="utf-8") as f:
            f.write(found)
    else:
        print("NOT FOUND in %d candidates (%.0fs)" % (n, time.time() - t0))


if __name__ == "__main__":
    main()
