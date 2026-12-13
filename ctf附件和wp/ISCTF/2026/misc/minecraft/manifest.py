import sys, zipfile, re, io
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\manifest.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
names = z.namelist()
P("entries=%d" % len(names))

for target in ("META-INF/MANIFEST.MF", "META-INF/MOJANGCS.SF"):
    data = z.read(target)
    P("\n" + "=" * 70)
    P("%s  %d bytes  %d lines" % (target, len(data), data.count(b"\n")))
    text = data.decode("utf-8", "replace")
    lines = text.splitlines()
    P("head 20 lines:")
    for l in lines[:20]:
        P("   %r" % l)
    # 抽所有 Name: 值
    nm = [l[6:].strip() for l in lines if l.startswith("Name: ")]
    P("Name: entries = %d" % len(nm))
    # 找不在 jar 条目里的 Name（额外注入）
    nameset = set(names)
    extra = [x for x in nm if x not in nameset]
    P("Name entries NOT present as jar entries: %d" % len(extra))
    for x in extra[:40]:
        P("   EXTRA %r" % x)
    # 找非路径形态的 Name（像是文本/flag）
    weird = [x for x in nm if not re.match(r"^[\w\-./\[\]$]+$", x) or len(x) > 160]
    P("weird names: %d" % len(weird))
    for x in weird[:40]:
        P("   WEIRD %r" % x)
    # 搜 flag 关键词
    for kw in (b"ISCTF", b"flag", b"Part", b"Your_Own", b"ConGratu", b"on5_On", b"C0mpl"):
        P("  kw %-10s appears %d" % (kw.decode(), data.count(kw)))
    # 非 ASCII / 非 base64 字符
    odd = set()
    for ch in data:
        c = chr(ch)
        if c < 32 and c not in (9, 10, 13):
            odd.add(("ctrl", hex(ch)))
    P("  control chars: %r" % sorted(odd))

z.close()
OUT.close()
