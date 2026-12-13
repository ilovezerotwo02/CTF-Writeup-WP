import zipfile, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(Z)
d = z.read(".minecraft/versions/ISCTF/ISCTF.jar")

import io
jf = zipfile.ZipFile(io.BytesIO(d))
t = jf.read("assets/minecraft/texts/splashes.txt").decode("utf-8", "replace")
lines = t.split("\n")
print("lines:", len(lines), "bytes:", len(t.encode()))
for i, l in enumerate(lines):
    if "\u00a7" in l:
        print("L%03d %r  codes=%r" % (i + 1, l, "".join(l[k+1] for k, c in enumerate(l) if c == "\u00a7" and k + 1 < len(l))))
print()
t2 = jf.read("assets/minecraft/texts/postcredits.txt").decode("utf-8", "replace")
print("postcredits repr:", repr(t2))
print()
t3 = jf.read("assets/minecraft/texts/credits.json").decode("utf-8", "replace")
print("credits has section sign:", "\u00a7" in t3, "count:", t3.count("\u00a7"))
