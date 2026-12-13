import sys, os, re, subprocess, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'ez_wuwa.exe')

FAIL = ('共鸣技能尚在冷却', '共鸣能量尚未充满', '声骸技能尚在冷却',
        '重击需要两层回路', '本幕补给已经用完', '该角色已经在场', '请输入当前菜单中的操作', '请选择菜单中的编号')


class G:
    def __init__(self):
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=0, cwd=HERE)
        os.set_blocking(self.p.stdout.fileno(), False)
        self.log = ''

    def rd(self, t=0.14):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.07
            else:
                time.sleep(0.004)
        s = out.decode('utf-8', 'replace')
        self.log += s
        return s

    def send(self, s, t=0.14):
        if self.p.poll() is not None:
            raise RuntimeError('exited')
        self.p.stdin.write((str(s) + '\n').encode())
        self.p.stdin.flush()
        return self.rd(t)

    def kill(self):
        try:
            self.p.kill()
        except Exception:
            pass


def cur_turn(text):
    m = re.findall(r'回合 (\d+)/(\d+)', text)
    return (int(m[-1][0]), int(m[-1][1])) if m else (None, None)


def run(name='', limit=900, route='1', soul='1'):
    g = G()
    g.rd(0.5)
    named = False
    pending = list('435628171')  # 解放 技能 声骸 闪避 重击 补给 切换 普攻
    for _ in range(limit):
        tail = g.log[-2600:]
        if 'ISCTF{' in tail and '领取纪念' in tail and 'a 领取纪念（已完成）' in tail:
            break
        if '【旅途留念】' in tail and not named:
            named = True
            g.send('n'); g.send(name)
            g.send('p', 0.30); g.send('c', 0.30); g.send('a', 0.30)
            continue
        t = tail.rstrip()
        if not t.endswith('>'):
            if g.p.poll() is not None:
                break
            g.rd(0.10); continue
        if '1 开始试炼' in tail:
            g.send('1'); continue
        if '选择路线' in tail and '强袭' in tail and '迂回' in tail:
            g.send(route); continue
        if '声骸：' in tail and '鸣钟之龟' in tail and '无冠者' in tail:
            g.send(soul); continue
        if '1 普攻' in tail:
            before = cur_turn(g.log)
            # probe actions in priority order
            order = ['4', '3', '5', '2', '1']
            acted = False
            for a in order:
                out = g.send(a, 0.16)
                if any(f in out for f in FAIL):
                    continue
                acted = True
                break
            if not acted:
                g.send('1', 0.16)
            continue
        g.send('1', 0.14)
    g.kill()
    fl = re.findall(r'ISCTF\{[0-9a-f]{64}\}', g.log)
    return fl, g.log


if __name__ == '__main__':
    fl, log = run(sys.argv[1] if len(sys.argv) > 1 else '')
    open(os.path.join(HERE, 'play2.log'), 'w', encoding='utf-8').write(log)
    print('flags', len(fl))
    for f in fl:
        print(' ', f)
    for ln in log.split('\n'):
        if any(k in ln for k in ('幕校准完成', '战斗评级', '本轮记录', '四幕到访', '失败', '失去战斗能力', '封存', '成长完成')):
            print('  *', ln.strip())
