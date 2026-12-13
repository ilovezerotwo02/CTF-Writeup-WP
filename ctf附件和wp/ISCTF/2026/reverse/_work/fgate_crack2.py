"""Fast direct-product dictionary attack on FridaGate's SHA-256 preimage."""
import hashlib, itertools, sys, time
TARGET = bytes.fromhex('07f9dfe91dff514a6ca03210b9642d60385d5c437b273ec45b36674e531912d0')

base = """frida fr1d4 fr1da frid4 fird4 gate g4t3 gat3 hook h00k h0ok hooking hook3d
bypass byp4ss p4ss pass 4nd and 1s is th3 the 0nly only w4y way y0u you m3 me
taffy t4ffy flag fl4g fl4gg 1n in n0t not 34sy e4sy easy fun love l0v3 cute
me0w meow ny4n cat n3k0 h1dd3n hidden s3cr3t secret java j4v4 smali d3x dex apk
android 4ndro1d native n4t1v3 opaque 0p4qu3 branch br4nch route r0ut3 state st4t3
check ch3ck digest d1g3st sha sha256 hash h4sh true tru3 null v01d void magic x0r
xor rot r0t byte byt3 welcome w3lc0me c0ngr4tz win w1n success succ3ss ok 0k yes
blue blu3 shark sh4rk isctf ctf 2026 2o26 rev r3v reverse one 0ne door d00r open
0p3n key k3y h4x hax cr4ck crack shell sh3ll root r00t god g0d gg ez p4tch patch
r3v3rs3 th3 d4m4g3 0ld w0rld r3b0rn c0l0rs c0d3 code v3r1fy verify 1dnt1ty identity
n0w now g0 go h0me home b4ck back ag41n again f0und found f1nd find 4ll all
""".split()
words = []
for w in dict.fromkeys(base):
    words.append(w)
    if len(w) > 2:
        words.append(w.capitalize())
        words.append(w.upper())
words = list(dict.fromkeys(words))
print('vocab', len(words), flush=True)

def emit(p):
    for s in ('ISCTF{' + p + '}', 'ISCTF{' + p):
        if hashlib.sha256(s.encode()).digest() == TARGET:
            print('FOUND', repr(s), flush=True)
            return True
    return False

t0 = time.time(); n = 0
for k in (1, 2, 3):
    for combo in itertools.product(words, repeat=k):
        p = '_'.join(combo)
        if len(p) > 22: continue
        n += 1
        if emit(p): sys.exit(0)
    print('k=', k, 'tried', n, '%.1fs' % (time.time()-t0), flush=True)
# 4-word combos, restricted to short words
short = [w for w in words if len(w) <= 6]
for combo in itertools.product(short, repeat=4):
    p = '_'.join(combo)
    if len(p) > 22: continue
    n += 1
    if emit(p): sys.exit(0)
print('total', n, '%.1fs' % (time.time()-t0), 'no match')
