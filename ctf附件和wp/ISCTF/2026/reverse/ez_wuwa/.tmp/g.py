import sys, re, time, os
sys.stdout.reconfigure(encoding='utf-8')


class G:
    def __init__(self, exe=r'.\ez_wuwa.exe'):
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=0)
        os.set_blocking(self.p.stdout.fileno(), False)
        self.buf = ''
        time.sleep(0.4)
        self.rd()

    def rd(self, t=0.35):
        end = time.time() + t
        out = b''
        while time.time() < end:
            try:
                c = self.p.stdout.read(65536)
            except Exception:
                c = None
            if c:
                out += c
                end = time.time() + 0.2
            else:
                time.sleep(0.02)
        s = out.decode('utf-8', 'replace')
        self.buf += s
        if len(self.buf) > 200000:
            self.buf = self.buf[-120000:]
        return s

    def send(self, s, t=0.35):
        if self.p.poll() is not None:
            raise RuntimeError('process exited rc=%s' % self.p.returncode)
        try:
            self.p.stdin.write((str(s) + '\n').encode())
            self.p.stdin.flush()
        except OSError as e:
            raise RuntimeError('stdin closed: %s' % e)
        return self.rd(t)

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


import subprocess
