import json, re, sys
d = json.load(open(r'D:\桌面\笔记\src\isctf\misc\minecraft\commands.json', encoding='utf-8'))
texts = []
for e in d:
    c = e['cmd']
    if 'tellraw' in c or 'title ' in c:
        for m in re.finditer(r'text:"([^"]*)"', c):
            texts.append((e['file'], tuple(e['chunk']), m.group(1)))
seen = set()
out = []
for f, ch, t in texts:
    if t in seen: continue
    seen.add(t)
    out.append('%s %s | %s' % (f, ch, t))
open(r'D:\桌面\笔记\src\isctf\misc\minecraft\alltext.txt', 'w', encoding='utf-8').write('\n'.join(out))
print(len(out))
