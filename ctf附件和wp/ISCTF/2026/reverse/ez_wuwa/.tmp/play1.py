import sys, re, time
sys.path.insert(0, '.')
from g import G

g = G()
log = open('play1.log', 'w', encoding='utf-8')

def out(s):
    log.write(s)
    log.flush()

out(g.send('1'))
out(g.send('1'))    # route 1 强袭
out(g.send('1'))    # 声骸 1
# now in battle
for step in range(40):
    # inspect state
    t = g.send('s')
    out(t)
    m = re.search(r'回合 (\d+)/(\d+)】守卫生命 (\d+) \| 在场 (\S+)', t)
    hp = re.search(r'生命 (\d+)/(\d+)', t)
    if not m:
        out('\n[no battle header]\n')
        break
    if int(m.group(3)) <= 0:
        out('\n[boss dead]\n')
        break
    # decide: 4 解放 if 共鸣>=100 -> but we don't parse; just try 重击/技能/普攻 rotation
    act = '1'
    t2 = g.send(act)
    out(t2)
    if '战斗评级' in t2 or '本幕校准完成' in t2:
        out('\n[act done]\n')
        break
g.close()
log.close()
print(open('play1.log', encoding='utf-8').read()[-3000:])
