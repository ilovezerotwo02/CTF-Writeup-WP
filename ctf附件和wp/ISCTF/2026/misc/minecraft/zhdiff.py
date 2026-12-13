import sys, zipfile, json, io
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\zhdiff.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)

H = "89515fcba78ad7a7eb961fb7ad5142e1498a923f"
zh = json.loads(z.read(".minecraft/assets/objects/%s/%s" % (H[:2], H)).decode("utf-8"))

jh = "".join(io.BytesIO(z.read(".minecraft/versions/ISCTF/ISCTF.jar")) and [])
import tempfile, os
tmp = os.path.join(os.environ.get("TEMP", "."), "ISCTF_jar_tmp.jar")
with open(tmp, "wb") as f:
    f.write(z.read(".minecraft/versions/ISCTF/ISCTF.jar"))
jz = zipfile.ZipFile(tmp)
en = json.loads(jz.read("assets/minecraft/lang/en_us.json").decode("utf-8"))
P("zh keys: %d   en_us(jar) keys: %d" % (len(zh), len(en)))

only_zh = set(zh) - set(en)
only_en = set(en) - set(zh)
P("\n--- keys only in zh_cn (%d) ---" % len(only_zh))
for k in sorted(only_zh):
    P("   + %-62s = %r" % (k, zh[k]))
P("\n--- keys only in en_us (%d) ---" % len(only_en))
for k in sorted(only_en):
    P("   - %-62s = %r" % (k, en[k]))

P("\n--- jukebox_song.* in zh_cn ---")
for k in sorted(zh):
    if k.startswith("jukebox_song."):
        P("   %-50s = %r" % (k, zh[k]))
P("\n--- jukebox_song.* in en_us ---")
for k in sorted(en):
    if k.startswith("jukebox_song."):
        P("   %-50s = %r" % (k, en[k]))

P("\n--- zh values pure-ASCII with digits (possible leet) ---")
for k, v in zh.items():
    if not isinstance(v, str) or len(v) < 6: continue
    if all(ord(c) < 128 for c in v) and any(c.isdigit() for c in v):
        P("   %-62s = %r" % (k, v))
OUT.close()
print("done")
