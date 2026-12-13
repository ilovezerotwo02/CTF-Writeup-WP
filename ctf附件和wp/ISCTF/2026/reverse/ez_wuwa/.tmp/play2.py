import sys, re, time, json
sys.path.insert(0, '.')
from g import G

g = G()
LOG = open('run_full.log', 'w', encoding='utf-8')


def out(s):
    LOG.write(s)
    LOG.flush()
    return s


def parse(t):
    st = {}
    m = re.search(r'【第(\d)幕 · (\S+)】', t)
    if m:
        st['act'] = int(m.group(1))
        st['name'] = m.group(2)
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
        st['echo'] = m.group(1)
        st['echocd'] = int(m.group(2))
    return st


def choose(t, st):
    if st.get('hp', 100) <= 35 and st.get('sup', 0) > 0:
        return '8'
    if st.get('res', 0) >= 100:
        return '4'
    cur = st.get('cur', '心')
    route, cd = st.get(cur, (0, 0))
    if route >= 2:
        return '2'
    if cd == 0:
        return '3'
    if st.get('echocd', 9) == 0:
        return '5'
    if route >= 1:
        return '2' if route >= 2 else '1'
    return '1'


t = out(g.send('1'))
act = 1
acts_done = 0
for cycle in range(400):
    st = parse(t)
    if '1 选择路线与声骸' in t or '路线：1 强袭' in t:
        # pre-battle
        t = out(g.send('1'))          # 选择路线
        t = out(g.send('2'))          # 迂回 (shield) -> or 1
        t = out(g.send('1'))          # 声骸
        continue
    if '声骸：1' in t:
        t = out(g.send('1'))
        continue
    if '选择领队' in t:
        t = out(g.send('1'))
        continue
    if '1 普攻' in t:
        a = choose(t, st)
        t = out('>> ACT %s\n' % a + g.send(a))
        continue
    if '战斗评级' in t or '本幕校准完成' in t:
        acts_done += 1
        out('=========== act %d cleared\n' % acts_done)
        # try continue
        t = out(g.send('1'))
        continue
    if '归环庭' in t and '清点收获' in t:
        t = out(g.send('p'))
        continue
    # fallback: press enter
    t = out(g.send(''))
    if '退出' in t and '试炼记录已收束' in t:
        break
LOG.write('\n=== FINAL ===\n' + g.buf[-4000:])
LOG.close()
g.close()
print(open('run_full.log', encoding='utf-8').read()[-6000:])
