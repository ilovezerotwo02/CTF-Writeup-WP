import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\lateobj.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)

idx = json.loads(z.read(".minecraft/assets/indexes/34.json").decode("utf-8"))
objs = idx["objects"]

LATE = [
 "15e21ab5779da1e4c69d301e1ecbd33463beb8ed",
 "455ae2db4097aaabbbf2bf81a3b6afde49c5ff11",
 "5f1ad15f6eb502294ce0f8a17927265f8330735f",
 "89515fcba78ad7a7eb961fb7ad5142e1498a923f",
 "9410a2cf6d24ed0ac379792a3e432303d7791895",
 "9dcc0466e81cfdc139ea1051761dabfcee143607",
 "f592b17e10ee482b79dd4098fd596600e1588140",
]

# 反向映射
rev = {}
for name, meta in objs.items():
    rev.setdefault(meta["hash"], []).append(name)

P("=== LATE OBJECTS MAPPED TO NAMES ===")
for h in LATE:
    names = rev.get(h, ["<NOT IN INDEX 34>"])
    path = ".minecraft/assets/objects/%s/%s" % (h[:2], h)
    info = z.getinfo(path)
    data = z.read(path)
    P("\n--- %s  %d B  %s" % (h, info.file_size, info.date_time))
    for n in names:
        P("    name: %s" % n)
    head = data[:160]
    P("    head: %r" % head)
    # 若是可读文本则打印全文/摘要
    try:
        t = data.decode("utf-8")
        P("    TEXT utf-8 ok, %d chars" % len(t))
    except Exception as e:
        P("    binary (utf-8 fail: %s)" % type(e).__name__)
    OUT.flush()

OUT.close()
print("done")
