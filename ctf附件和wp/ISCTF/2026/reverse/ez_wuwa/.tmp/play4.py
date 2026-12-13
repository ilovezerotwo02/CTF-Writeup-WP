import sys, re
sys.path.insert(0, '.')
from g import G

g = G()
LOG = open('run3.log', 'w', encoding='utf-8')


def out(s):
    LOG.write(s)
    LOG.flush()
    return s


def parse(t):
    st = {}
    m = re.search(r'【第(\d)幕 · (\S+?)】', t)
    if m:
        st['act'] = int(m.group(1))
    m = re.search(r'生命 (\d+)/(\d+) \| 护盾 (\d+) \| 共鸣 (\d+) \| 协奏 (\d+)', t)
    if m:
        st['hp'], st['hpmax'], st['shield'], st['res'], st['con'] = [int(x) for x in m.groups()]
    m = re.search(r'回合 (\d+)/(\d+)】守卫生命 (\d+) \| 在场 (\S+)', t)
    if m:
        st['turn'], st['turnmax'], st['boss'], st['cur'] = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
    m = re.search(r'补给 (\d+) \| 协同 (\d+)', t)
    if m:
        st['sup'], st['syn'] = int(m.group(1)), int(m.group(2))
    for who in ('心', '锁瞑', '莉莉'):
        m = re.search(r'%s：回路 (\d+)/3，技能冷却 (\d+)' % who, t)
        if m:
            st[who] = (int(m.group(1)), int(m.group(2)))
    m = re.search(r'声骸 (\S+?)，冷却 (\d+)', t)
    if m:
        st['echo'], st['echocd'] = m.group(1), int(m.group(2))
    return st


last = ''
for i in range(1500):
    sc = g.buf[-1200:]
    if '试炼记录已收束' in sc or '本轮记录已封存' in sc:
        out('\n[END SEEN]\n')
        break
    if '1 普攻' in sc:
        st = parse(g.buf[-2500:])
        hp, sup, res = st.get('hp', 999), st.get('sup', 0), st.get('res', 0)
        cur = st.get('cur', '心')
        route, cd = st.get(cur, (0, 0))
        echocd = st.get('echocd', 9)
        if hp <= 45 and sup > 0:
            a = '8'
        elif res >= 100:
            a = '4'
        elif route >= 2:
            a = '2'
        elif cd == 0:
            a = '3'
        elif echocd == 0:
            a = '5'
        else:
            a = '1'
        out('\n>>[%s] hp=%s res=%s boss=%s route=%s cd=%s echo=%s ->%s\n' % (
            st.get('turn'), hp, res, st.get('boss'), route, cd, echocd, a))
        out(g.send(a, 0.4))
        continue
    if '选择路线与声骸' in sc:
        out('\n<<PREBATTLE>>\n')
        out(g.send('1', 0.4))
        out(g.send('1', 0.4))
        out(g.send('1', 0.4))
        continue
    if '声骸：1' in sc:
        out(g.send('1', 0.4)); continue
    if '选择领队' in sc:
        out(g.send('1', 0.4)); continue
    if '旅途留念' in sc:
        out('\n<<SOUVENIR MENU - try p>>\n')
        out(g.send('p', 0.4))
        continue
    if '清点收获' in sc:
        out(g.send('p', 0.4)); continue
    if '整理战绩' in sc:
        out(g.send('c', 0.4)); continue
    if '领取纪念' in sc:
        out(g.send('a', 0.4)); continue
    out(g.send('1', 0.4))

LOG.write('\n=== TAIL ===\n' + g.buf[-8000:])
LOG.close()
g.close()
print(open('run3.log', encoding='utf-8').read()[-7000:])
