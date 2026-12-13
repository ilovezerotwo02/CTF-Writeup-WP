import sys, os, subprocess, time, re
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'ez_wuwa.exe')


class G:
    def __init__(self):
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=0, cwd=HERE)
        os.set_blocking(self.p.stdout.fileno(), False)
        self.log = ''

    def rd(self, t=0.25):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.12
            else:
                time.sleep(0.008)
        s = out.decode('utf-8', 'replace')
        self.log += s
        return s

    def send(self, s, t=0.25):
        if self.p.poll() is not None:
            raise RuntimeError('exited rc=%s' % self.p.returncode)
        self.p.stdin.write((str(s) + '\n').encode())
        self.p.stdin.flush()
        return self.rd(t)

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


BATTLE = ['4', '2', '1', '5', '6', '7', '8', '3']


def last_screen(log):
    parts = log.rsplit('> ', 1)
    return log[-2500:]


def play(name=None, verbose=False, maxsteps=2500):
    g = G()
    g.rd(0.8)
    tried = {}
    phase = 0
    for step in range(maxsteps):
        tail = g.log[-3000:]
        # --- prep menu with p/c/a ---
        if 'p 清点收获' in tail:
            before = len(g.log)
            if name:
                g.send('n'); g.send(name)
            for k in ('p', 'c', 'a'):
                out = g.send(k, 0.45)
                if verbose and out.strip():
                    print('  [%s] %s' % (k, out.strip().split('\n')[0][:160]))
            continue
        # --- battle ---
        if '1 普攻' in tail:
            key = tail.rsplit('\n', 1)[0]
            # try choices in order, tracking rejections per screen signature
            sig = tail[-400:]
            got = False
            for c in BATTLE:
                g.send(c, 0.30)
                newtail = g.log[-3000:]
                if '尚在冷却' in newtail[len(tail)-200:] if len(newtail) > len(tail) - 200 else False:
                    continue
                if '无法' in newtail[-300:]:
                    continue
                if '不足' in newtail[-300:]:
                    continue
                got = True
                break
            continue
        # --- top menu ---
        if '1 开始试炼' in tail:
            g.send('1'); continue
        if '1 选择路线与声骸' in tail or '1 选择路线' in tail:
            g.send('1'); continue
        if '强袭' in tail and '迂回' in tail:
            g.send('1'); continue
        if '鸣钟之龟' in tail and '无冠者' in tail:
            g.send('1'); continue
        if '领取纪念' in tail or '整理战绩' in tail:
            g.send('a'); continue
        if g.p.poll() is not None:
            break
        g.send('1', 0.3)
    g.close()
    return g.log


if __name__ == '__main__':
    nm = sys.argv[1] if len(sys.argv) > 1 else None
    log = play(nm, verbose=True)
    open(os.path.join(HERE, 'play.log'), 'w', encoding='utf-8').write(log)
    print('=== LOG LEN', len(log))
    print(log[-5000:])
