import sys, os, struct, re, glob
sys.path.insert(0,".")
from client import Client
c=Client()
# refresh CSS + favicon
for p,fn in [("/static/css/style.css","css.css"),("/static/favicon.svg","favicon.svg")]:
    st,h,b=c.req(p); open(fn,"wb").write(b); print(fn, st, len(b))
print("=== favicon ===")
print(open("favicon.svg",encoding="utf-8",errors="replace").read())
print("=== css content/comments ===")
d=open("css.css",encoding="utf-8",errors="replace").read()
for m in re.finditer(r"/\*.*?\*/", d, re.S): print("CMT:", repr(m.group(0))[:180])
for m in re.finditer(r"content:\s*[^;]+;", d): print("CONTENT:", m.group(0)[:140])
print("=== jpeg/png trailing ===")
for f in glob.glob("dl_static_img_*"):
    b=open(f,"rb").read()
    if b[:2]==b"\xff\xd8":
        i=b.rfind(b"\xff\xd9")
        print(f, len(b), "jpeg_end_at", i+2, "tail", len(b)-(i+2) if i>=0 else "?", b[i+2:i+2+80])
        j=b.find(b"Exif")
        print("   exif_at", j, b[j:j+60] if j>0 else b"")
    elif b[:8]==b"\x89PNG\r\n\x1a\n":
        i=b.rfind(b"IEND")
        print(f, len(b), "iend_at", i, "tail", len(b)-(i+8) if i>0 else "?", b[i+8:i+8+80])
