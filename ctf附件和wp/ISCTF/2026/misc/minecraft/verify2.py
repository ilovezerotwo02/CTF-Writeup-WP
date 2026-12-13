import sys, base64, json, zipfile, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\verify2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

# ---------- 1) Part2 精确字节 ----------
B32 = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"
raw = base64.b32decode(B32)
P("b32 len:", len(B32), "-> bytes:", len(raw))
P("raw repr :", repr(raw))
P("raw hex  :", raw.hex())
P("ascii per char:")
for i, b in enumerate(raw):
    P("  [%2d] 0x%02X %r" % (i, b, chr(b)))

# ---------- 2) 现有 flag.txt 逐字符检查 ----------
fp = r"D:\桌面\笔记\src\isctf\misc\minecraft\flag.txt"
cur = open(fp, encoding="utf-8").read().strip()
P("\nflag.txt =", repr(cur), "len", len(cur))
P("chars:", " ".join("%s:%02X" % (c, ord(c)) for c in cur))

# ---------- 3) 重新拼 ----------
p1 = "ISCTF{ConGratu1ati"
p2 = raw.decode("ascii")
p3 = bytes.fromhex("596f75725f4f776e7d").decode("ascii")
P("\nP1 =", repr(p1))
P("P2 =", repr(p2))
P("P3 =", repr(p3))
P("P2 payload (strip 'Part 2: ') =", repr(p2[8:]))
cand = p1 + p2[8:] + "_" + p3
P("cand(underscore) =", repr(cand), "len", len(cand))
P("cand(none)       =", repr(p1 + p2[8:] + p3))
P("match flag.txt?", cand == cur)

# ---------- 4) zip 内 sounds.json / resourcepack ----------
ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)
P("\n=== zip entries matching sounds.json / pack.mcmeta / resourcepack ===")
for n in z.namelist():
    ln = n.lower()
    if ln.endswith("sounds.json") or ln.endswith("pack.mcmeta") or "resourcepack" in ln or "resource_pack" in ln:
        i = z.getinfo(n)
        P("  %-80s %8d  %s" % (n, i.file_size, i.date_time))

# assets index -> minecraft/sounds.json object hash + 该 object 的 zip 时间
for cand_idx in (".minecraft/assets/indexes/34.json", ".minecraft/assets/indexes/33.json"):
    try:
        idx = json.loads(z.read(cand_idx).decode("utf-8"))
    except KeyError:
        continue
    objs = idx.get("objects", {})
    P("\n=== %s : objects=%d" % (cand_idx, len(objs)))
    for key in ("minecraft/sounds.json",):
        if key in objs:
            h = objs[key]["hash"]
            P("  %s -> hash=%s size=%s" % (key, h, objs[key].get("size")))
            zp = ".minecraft/assets/objects/%s/%s" % (h[:2], h)
            try:
                i = z.getinfo(zp)
                P("     zip entry time=%s size=%d" % (i.date_time, i.file_size))
                b = z.read(zp)
                P("     first 200 bytes:", b[:200])
                j = json.loads(b.decode("utf-8"))
                P("     total sound keys:", len(j))
                hits = [k for k in j if "ham" in k.lower() or "dystopia" in k.lower()]
                P("     ham/dystopia keys:", hits)
                for k in hits:
                    P("       %s = %s" % (k, json.dumps(j[k], ensure_ascii=False)))
            except KeyError:
                P("     !! object not in zip")
        else:
            P("  %s NOT in index" % key)

# ---------- 5) 所有 Nov-2026 的 zip 条目（完整，不限 assets） ----------
P("\n=== ALL zip entries with date_time >= (2026,11,1,0,0,0) ===")
cnt = 0
for i in z.infolist():
    if i.date_time >= (2026, 11, 1, 0, 0, 0):
        cnt += 1
        P("  %-85s %10d  %s" % (i.filename, i.file_size, i.date_time))
P("count:", cnt)
OUT.close()
print("done")
