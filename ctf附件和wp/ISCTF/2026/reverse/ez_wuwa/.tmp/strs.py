import sys, re
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
# walk from 0xed400 to 0xee600, split on NUL, decode utf-8
base = 0xed400
end = 0xee600
cur = b''
start = base
out = []
for i in range(base, end):
    b = d[i]
    if b == 0:
        if cur:
            out.append((start, cur))
        cur = b''
        start = i + 1
    else:
        if not cur:
            start = i
        cur += bytes([b])
if cur:
    out.append((start, cur))
for off, s in out:
    try:
        t = s.decode('utf-8')
    except Exception:
        continue
    if any('\u4e00' <= c <= '\u9fff' for c in t) or len(t) > 3:
        va = 0x1400ef000 + (off - 0xece00)
        print(hex(va), repr(t))
