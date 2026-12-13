from pathlib import Path
import subprocess, concurrent.futures
root=Path('/mnt/d/桌面/jdxab/reverse/2_EREBOS/attachments/__triage_extract__/src/erebos')
target=(root/'target.bin').read_bytes()
print('target', target.hex(), flush=True)

def oracle(t):
    r=subprocess.run(['./loom_oracle', t.hex()], cwd=root,
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
    return r.stdout[:32]

# 1) Last-byte search: tickets = target[0:31] + [b]
def test_last(i):
    x=target[:31]+bytes([i])
    out=oracle(x)
    return i, x.hex(), out.hex(), out==target

found=None
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
    for i,h,oh,match in ex.map(test_last, range(256)):
        if match:
            print('LAST_FOUND', i, h, flush=True)
            found=i
            break
if found is not None:
    ticket=target[:31]+bytes([found])
    print('TICKET', ticket.hex(), flush=True)
    # Verify with original loom
    r=subprocess.run(['./loom', ticket.hex()], cwd=root,
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print('loom stdout:', repr(r.stdout), flush=True)
    print('loom stderr:', repr(r.stderr), flush=True)
else:
    print('no last-byte match, trying random tickets', flush=True)
    import os
    for _ in range(100):
        x=os.urandom(32)
        out=oracle(x)
        if out==target:
            print('RANDOM_MATCH', x.hex(), flush=True)
            break
    print('done', flush=True)
