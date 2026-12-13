import sys, os, subprocess, time, re, random
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ez_wuwa.exe')

class G:
    def __init__(self):
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=0, cwd=os.path.dirname(EXE))
        os.set_blocking(self.p.stdout.fileno(), False)
        self.log = ''
    def rd(self, t=0.30):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.15
            else:
                time.sleep(0.01)
        s = out.decode('utf-8', 'replace')
        self.log += s
        return s
    def send(self, s, t=0.30):
        if self.p.poll() is not None:
            raise RuntimeError('exited rc=%s' % self.p.returncode)
        self.p.stdin.write((str(s) + '\n').encode())
        self.p.stdin.flush()
        return self.rd(t)
    def close(self):
        try: self.p.kill()
        except Exception: pass


def play(name=None, verbose=True, maxsteps=4000):
    g = G()
    g.rd(0.8)
    steps = 0
    last = ''
    while steps < maxsteps:
        steps += 1
        buf = g.log
        tail = buf[-3000:]
        # decide
        if '请选择' in tail or '> ' in tail or '请输入' in tail or '：' in tail[-200:]:
            pass
        # priority: souvenir / memorial / harvest
        act = None
        m = re.findall(r'第(\d)幕', tail)
        if m: act = int(m[-1])
        # if prep menu present (offers p/c/a) -> press them
        if 'p 清点收获' in tail or 'c 整理战绩' in tail or 'a 领取纪念' in tail:
            for k in ('p', 'c', 'a'):
                if k in tail[tail.rfind('通用操作') if '通用操作' in tail else 0:]:
                    pass
            # try p then c then a
            for k in ('p','c','a','n'):
                if name and k == 'n':
                    g.send('n'); g.send(name)
                    continue
                out = g.send(k)
                if verbose and out.strip():
                    print('[%s] %s' % (k, out.strip()[:400]))
            continue
        # battle menu
        if '1 普攻' in tail:
            # pick strongest available: 4 (解放) if 共鸣 full, 3 skill, 2 heavy, 5 echo
            choice = '1'
            if '共鸣 100' in tail: choice = '4'
            else: choice = '3'
            out = g.send(choice)
            continue
        # generic numbered menu
        if '1 开始试炼' in tail:
            g.send('1'); continue
        if '1 选择路线' in tail:
            g.send('1'); continue
        if '强袭' in tail and '迂回' in tail:
            g.send('1'); continue
        if '鸣钟之龟' in tail and '无冠者' in tail:
            g.send('1'); continue
        if '领取纪念' in tail:
            g.send('a'); continue
        if '战斗结束' in tail or '分数' in tail:
            g.send('1'); continue
        # fallback
        if g.p.poll() is not None:
            break
        out = g.send('1')
        if not out.strip():
            time.sleep(0.2)
    g.close()
    return g.log


if __name__ == '__main__':
    nm = sys.argv[1] if len(sys.argv) > 1 else None
    log = play(nm)
    open('play.log', 'w', encoding='utf-8').write(log)
    print('LOG LEN', len(log))
    print(log[-4000:])
