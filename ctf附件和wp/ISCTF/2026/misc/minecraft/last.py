import sys, os, re, json, zipfile, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\last.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

DIM = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"

P("=" * 60); P("A. ASCII runs (>=6) inside chunk slack")
runs_total = 0
seen = collections.Counter()
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        raw = open(os.path.join(d, fn), "rb").read()
        for i in range(1024):
            v = int.from_bytes(raw[i*4:i*4+4], "big")
            if v == 0: continue
            st, cnt = v >> 8, v & 0xFF
            if cnt == 0: continue
            blob = raw[st*4096:(st+cnt)*4096]
            ln = int.from_bytes(blob[0:4], "big")
            tail = blob[5+ln:]
            for mt in re.finditer(rb"[\x20-\x7e]{6,}", tail):
                s = mt.group().decode("ascii", "replace")
                runs_total += 1
                seen[s] += 1
                P("  %s/%s (%d) off=%d %r" % (sub, fn, i, mt.start(), s[:120]))
P("  ascii runs total=%d unique=%d" % (runs_total, len(seen)))

P("\n" + "=" * 60); P("B. players/stats full")
sp = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\players\stats"
for fn in os.listdir(sp):
    j = json.load(open(os.path.join(sp, fn), encoding="utf-8"))
    P("  file=%s" % fn)
    P("  stats=%s" % json.dumps(j.get("stats", {}), ensure_ascii=False, indent=1)[:2000])
    P("  DataVersion=%s" % j.get("DataVersion"))

P("\n" + "=" * 60); P("C. jar data/ subdirs + counts, and jukebox_song list")
jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
cnt = collections.Counter()
for n in z.namelist():
    if n.startswith("data/"):
        parts = n.split("/")
        key = "/".join(parts[:3])
        cnt[key] += 1
for k in sorted(cnt):
    P("  %-45s %d" % (k, cnt[k]))
P("\n  jukebox_song files:")
for n in z.namelist():
    if "jukebox_song" in n:
        P("    %-60s %d" % (n, z.getinfo(n).file_size))
P("\n  non png/json/txt/class/nbt under assets/minecraft (top 3 levels):")
ext = collections.Counter()
for n in z.namelist():
    if n.startswith("assets/minecraft/"):
        e = os.path.splitext(n)[1] or "<none>"
        ext[e] += 1
P("    %r" % dict(ext))
OUT.close()
