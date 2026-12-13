import sys, os, zipfile, hashlib, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\orphan2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)
DST = r"D:\桌面\笔记\src\isctf\misc\minecraft\orphans"
os.makedirs(DST, exist_ok=True)

targets = [
    ".minecraft/assets/objects/79/7975165ad4a3c0cb3c05078b914eac0f2c3b5f5f",
    ".minecraft/assets/objects/0f/0f670c974705eb4868baf9d6760ad2f5ea52fc2b",
]
for t in targets:
    try:
        data = z.read(t)
    except KeyError:
        P("MISSING", t); continue
    h = hashlib.sha1(data).hexdigest()
    P("\n=== %s" % t)
    P("  bytes:", len(data), " sha1(actual):", h, " name-match:", t.endswith(h))
    P("  magic:", data[:16].hex(), repr(data[:32]))
    out = os.path.join(DST, h)
    open(out, "wb").write(data)
    P("  saved:", out)
    # try text
    for enc in ("utf-8", "utf-16"):
        try:
            s = data.decode(enc)
            P("  decodes as %s, chars=%d" % (enc, len(s)))
            P("  head:", repr(s[:400]))
            for kw in ("ISCTF", "flag", "ConGratu", "on5_", "Your_Own", "Part", "morse", "ham", "dystopia"):
                if kw in s: P("  HIT", kw, s.count(kw))
            break
        except Exception:
            continue
    else:
        P("  not text")
    # try json keys if text
    try:
        j = json.loads(data.decode("utf-8"))
        if isinstance(j, dict):
            P("  json dict keys:", len(j))
            ks = [k for k in j if any(x in k.lower() for x in ("ham", "dystopia", "jukebox", "record", "music"))]
            P("  relevant keys:", ks[:20])
            for k in ks[:20]: P("     ", k, "=", j[k])
    except Exception:
        pass
OUT.close()
