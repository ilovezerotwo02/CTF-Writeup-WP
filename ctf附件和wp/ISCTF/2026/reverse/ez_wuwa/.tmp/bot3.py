import sys, os, re, subprocess, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'ez_wuwa.exe')

FAIL = ('共鸣技能尚在冷却', '共鸣能量尚未充满', '声骸技能尚在冷却',
        '重击需要两层回路', '本幕补给已经用完', '该角色已经在场',
        '请输入当前菜单中的操作', '请选择菜单中的编号')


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


def run(name='', limit=2000, route='1', soul='1', lead='1', act4=True):
    g = G()
    g.rd(0.5)
    named = False
    marks = set()
    for _ in range(limit):
        tail = g.log[-3000:]
        if g.p.poll() is not None:
            break
        t = tail.rstrip()
        if not t.endswith('>'):
            g.rd(0.10)
            continue
        # 旅途留念 handling: do p/c/a once per appearance-signature
        if '【旅途留念】' in tail and 'a 领取纪念（已完成）' not in tail and '1 开始试炼' in g.log:
            sig = (tail.count('（已完成）'), 'battle' in tail)
            if sig not in marks:
                marks.add(sig)
                if not named:
                    named = True
                    g.send('n'); g.send(name)
                for k in ('p', 'c', 'a'):
                    if k + ' 清点收获' in g.log or True:
                        out = g.send(k, 0.30)
                        if '已完成' in out:
                            break
                continue
        if '1 开始试炼' in tail:
            g.send('1'); continue
        if '选择路线' in tail and '强袭' in tail and '迂回' in tail:
            g.send(route); continue
        if '声骸：' in tail and '鸣钟之龟' in tail and '无冠者' in tail:
            g.send(soul); continue
        if '选择领队' in tail and '心' in tail:
            g.send(lead); continue
        if '1 锻锋' in tail or '1 锻锋：' in tail:
            g.send('1'); continue
        if '1 普攻' in tail:
            for a in ['4', '3', '5', '2', '1']:
                out = g.send(a, 0.16)
                if any(f in out for f in FAIL):
                    continue
                break
            continue
        g.send('1', 0.14)
    g.kill()
    fl = re.findall(r'ISCTF\{[0-9a-f]{64}\}', g.log)
    return fl, g.log


if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else ''
    route = sys.argv[2] if len(sys.argv) > 2 else '1'
    soul = sys.argv[3] if len(sys.argv) > 3 else '1'
    lead = sys.argv[4] if len(sys.argv) > 4 else '1'
    fl, log = run(name, route=route, soul=soul, lead=lead)
    open(os.path.join(HERE, 'play3.log'), 'w', encoding='utf-8').write(log)
    print('route', route, 'soul', soul, 'lead', lead, 'flags', len(set(fl)))
    for f in dict.fromkeys(fl):
        print(' ', f)
    for ln in log.split('\n'):
        if any(k in ln for k in ('幕校准完成', '战斗评级', '本轮记录', '四幕到访', '失去战斗能力',
                                 '封存', '收获已清点', '战绩已整理', '纪念已领取', '守卫退去', '归环庭')):
            print('  *', ln.strip())
