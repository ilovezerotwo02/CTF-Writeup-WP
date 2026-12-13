import subprocess, sys, time, os
sys.stdout.reconfigure(encoding='utf-8')

p = subprocess.Popen([r'.\ez_wuwa.exe'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, bufsize=0)

def rd(t=0.6):
    end = time.time() + t
    out = b''
    os.set_blocking(p.stdout.fileno(), False)
    while time.time() < end:
        try:
            c = p.stdout.read(65536)
        except Exception:
            c = None
        if c:
            out += c
            end = time.time() + 0.3
        else:
            time.sleep(0.05)
    os.set_blocking(p.stdout.fileno(), True)
    return out.decode('utf-8', 'replace')

def send(s, t=0.8):
    p.stdin.write((s + '\n').encode())
    p.stdin.flush()
    return rd(t)

print(rd(1.0))
print('=== 1')
print(send('1'))
print('=== 2')
print(send('2'))
