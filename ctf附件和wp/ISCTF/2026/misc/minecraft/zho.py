import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\zho.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

A = r"D:\桌面\笔记\src\isctf\misc\minecraft\orphans\0f670c974705eb4868baf9d6760ad2f5ea52fc2b"  # 20:59 version
B = r"D:\桌面\笔记\src\isctf\misc\minecraft\orphans\89515fcba78ad7a7eb961fb7ad5142e1498a923f"  # indexed 22:41

ja = json.load(open(A, encoding="utf-8"))
try:
    jb = json.load(open(B, encoding="utf-8"))
except FileNotFoundError:
    import zipfile
    z = zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
    jb = json.loads(z.read(".minecraft/assets/objects/89/89515fcba78ad7a7eb961fb7ad5142e1498a923f"))
    open(B, "wb").write(z.read(".minecraft/assets/objects/89/89515fcba78ad7a7eb961fb7ad5142e1498a923f"))

P("A(orphan 20:59) keys:", len(ja), "  B(indexed 22:41) keys:", len(jb))
ka, kb = set(ja), set(jb)
P("\n=== only in B (indexed, newer) ===")
for k in sorted(kb - ka):
    P("  + %s = %r" % (k, jb[k]))
P("\n=== only in A (orphan, older) ===")
for k in sorted(ka - kb):
    P("  - %s = %r" % (k, ja[k]))
P("\n=== value diffs on common keys ===")
n = 0
for k in sorted(ka & kb):
    if ja[k] != jb[k]:
        n += 1
        P("  ~ %s\n      A=%r\n      B=%r" % (k, ja[k], jb[k]))
P("total value diffs:", n)

P("\n=== keyword hits in A ===")
for k, v in ja.items():
    s = str(v)
    for kw in ("ISCTF", "flag", "ConGratu", "on5_", "Your_Own", "morse", "base32", "Part"):
        if kw in s:
            P("  [%s] %s = %r" % (kw, k, v))
            break
P("\n=== keyword hits in B ===")
for k, v in jb.items():
    s = str(v)
    for kw in ("ISCTF", "flag", "ConGratu", "on5_", "Your_Own", "morse", "base32", "Part"):
        if kw in s:
            P("  [%s] %s = %r" % (kw, k, v))
            break
OUT.close()
