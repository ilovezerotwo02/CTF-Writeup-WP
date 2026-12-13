import sys, re
sys.path.insert(0, '.')
from g import G

g = G()
LOG = open('run2.log', 'w', encoding='utf-8')


def out(s):
    LOG.write(s)
    LOG.flush()
    return s


def state():
    return out(g.send('s', 0.45))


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
    m = re.search(r'敌方意图：(\S+?)[，。]', t)
    if m:
        st['intent'] = m.group(1)
    return st


rounds = 0
while rounds < 600:
    rounds += 1
    st = parse(state())
    # refresh last battle screen
    cur_screen = g.buf[-2500:]
    if '1 选择路线与声骸' in cur_screen and '1 普攻' not in cur_screen:
        out('\n<<PREBATTLE act %s>>\n' % st.get('act'))
        out(g.send('1', 0.4))   # 选路线
        out(g.send('1', 0.4))   # 强袭
        out(g.send('1', 0.4))   # 鸣钟之龟
        continue
    if '选择领队' in cur_screen:
        out(g.send('1', 0.4)); continue
    if '1 普攻' not in cur_screen:
        # maybe result screen
        out('\n<<NONBATTLE>>\n' + cur_screen[-600:])
        out(g.send('1', 0.4))
        if '试炼记录已收束' in g.buf[-800:]:
            break
        continue

    hp = st.get('hp', 999)
    sup = st.get('sup', 0)
    res = st.get('res', 0)
    echo_name = st.get('echo', '鸣钟之龟')
    cur = st.get('cur', '心')
    route, cd = st.get(cur, (0, 0))
    intent = st.get('intent', '')

    if hp <= 40 and sup > 0:
        a = '8'
    elif res >= 100:
        a = '4'
    elif route >= 2:
        a = '2'
    elif cd > 0 and st.get('echocd', 9) == 0:
        a = '5'
    elif cd > 0:
        a = '1'
    else:
        a = '3'
    out('\n>> hp=%s res=%s con=%s boss=%s route=%s cd=%s turn=%s/%s -> %s\n'
        % (hp, res, st.get('con'), st.get('boss'), route, cd, st.get('turn'), st.get('turnmax'), a))
    out(g.send(a, 0.45))
    if '试炼记录已收束' in g.buf[-600:]:
        break

LOG.write('\n=== TAIL ===\n' + g.buf[-5000:])
LOG.close()
g.close()
print(open('run2.log', encoding='utf-8').read()[-5000:])
