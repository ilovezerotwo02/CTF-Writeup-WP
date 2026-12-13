import sys, os, re, subprocess, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'ez_wuwa.exe')


class G:
    def __init__(self):
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=0, cwd=HERE)
        os.set_blocking(self.p.stdout.fileno(), False)
        self.log = ''

    def rd(self, t=0.16):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.08
            else:
                time.sleep(0.005)
        s = out.decode('utf-8', 'replace')
        self.log += s
        return s

    def send(self, s, t=0.16):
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


def run(name, limit=500):
    g = G()
    g.rd(0.5)
    named = False
    got = []
    for _ in range(limit):
        tail = g.log[-3000:]
        if 'ISCTF{' in g.log:
            pass
        if '【旅途留念】' in tail and 'p 清点收获（已完成）' in tail and 'a 领取纪念（已完成）' in tail:
            break
        if '【旅途留念】' in tail and not named:
            named = True
            g.send('n')
            g.send(name)
            g.send('p', 0.3); g.send('c', 0.3); g.send('a', 0.3)
            continue
        if '1 开始试炼' in tail and tail.rstrip().endswith('>'):
            g.send('1'); continue
        if tail.rstrip().endswith('>'):
            if '1 选择路线' in tail: g.send('1'); continue
            if '迂回' in tail and '强袭' in tail: g.send('1'); continue
            if '鸣钟之龟' in tail and '无冠者' in tail: g.send('1'); continue
            if '1 普攻' in tail: g.send('1', 0.15); continue
        if g.p.poll() is not None:
            break
        g.send('1', 0.15)
    g.kill()
    fl = re.findall(r'ISCTF\{[0-9a-f]{64}\}', g.log)
    return fl, g.log


if __name__ == '__main__':
    for nm in sys.argv[1:]:
        fl, log = run(nm)
        print('name=%-16r flags=%d %s' % (nm, len(fl), fl))
        sys.stdout.flush()
