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

    def rd(self, t=0.20):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.10
            else:
                time.sleep(0.006)
        s = out.decode('utf-8', 'replace')
        self.log += s
        return s

    def send(self, s, t=0.20):
        if self.p.poll() is not None:
            raise RuntimeError('exited rc=%s' % self.p.returncode)
        try:
            self.p.stdin.write((str(s) + '\n').encode())
            self.p.stdin.flush()
        except OSError as e:
            raise RuntimeError('stdin err %s' % e)
        return self.rd(t)

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


def run(name='testname', limit=400):
    g = G()
    g.rd(0.6)
    done_prep = False
    for i in range(limit):
        tail = g.log[-4000:]
        if 'p 清点收获' in tail and not done_prep:
            done_prep = True
            if name:
                g.send('n'); g.send(name)
            for k in ('p', 'c', 'a'):
                g.send(k, 0.30)
            continue
        if '1 开始试炼' in tail and tail.rstrip().endswith('>'):
            g.send('1'); done_prep = False; continue
        if '1 选择路线' in tail and tail.rstrip().endswith('>'):
            g.send('1'); continue
        if '强袭' in tail and '迂回' in tail and tail.rstrip().endswith('>'):
            g.send('1'); continue
        if '鸣钟之龟' in tail and tail.rstrip().endswith('>'):
            g.send('1'); continue
        if '1 普攻' in tail:
            g.send('1', 0.18); continue
        if g.p.poll() is not None:
            break
        g.send('1', 0.18)
    g.close()
    return g.log


if __name__ == '__main__':
    nm = sys.argv[1] if len(sys.argv) > 1 else 'testname'
    log = run(nm)
    open(os.path.join(HERE, 'play.log'), 'w', encoding='utf-8').write(log)
    print('LEN', len(log))
    print(log[-6000:])
