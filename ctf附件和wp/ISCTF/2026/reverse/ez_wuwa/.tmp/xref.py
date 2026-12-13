import re, sys
sys.stdout.reconfigure(encoding='utf-8')
s = open('dis.txt', encoding='utf-8', errors='replace').read()
base = 0x1400ef000 - 0xece00

def va(fo):
    return base + fo

targets = {
    '输入新的编队名称': 0xed808,
    '编队名称过长': 0xed838,
    '编队名称已设置': 0xed861,
    '编队名称含无法显示': 0xed880,
    '定鸣锚': 0xed9eb,
    '旅途留念': 0xedf95,
    '归环庭的余响': 0xee4aa,
    '本轮记录已封存': 0xee3f7,
    '试炼记录已收束': 0xee3cb,
    '战斗评级': 0xedb15,
    '累计分数': 0xedb4a,
    '获胜幕数': 0xeda2a,
}
for name, fo in targets.items():
    v = va(fo)
    pat = '0x%x' % v
    hits = [m.start() for m in re.finditer(re.escape(pat), s)]
    print('%-18s va=%s hits=%d' % (name, pat, len(hits)))
    for h in hits[:6]:
        ls = s.rfind('\n', 0, h) + 1
        print('    ', s[ls:s.find('\n', ls)].strip()[:140])
