import sys, re
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
# scan whole file for UTF-8 CJK sequences and ascii strings >= 6
res = []
for m in re.finditer(rb'(?:[\x20-\x7e]{6,})', d):
    res.append((m.start(), m.group().decode('latin1')))
print('ascii strings', len(res))
cjk = []
for m in re.finditer(rb'(?:[\xe4-\xe9][\x80-\xbf]{2}){3,}', d):
    try:
        s = m.group().decode('utf-8')
    except Exception:
        continue
    cjk.append((m.start(), s))
print('cjk strings', len(cjk))
for off, s in cjk[:80]:
    print(hex(off), s[:120])
