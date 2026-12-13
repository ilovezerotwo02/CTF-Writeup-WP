"""FridaGate: try to recover the 25-byte SHA-256 preimage from common CTF leetspeak phrases."""
import hashlib, itertools, sys

TARGET = bytes.fromhex('07f9dfe91dff514a6ca03210b9642d60385d5c437b273ec45b36674e531912d0')

words = [
 'frida','fr1d4','fr1da','frid4','fird4','gate','g4t3','gat3','g8','hook','h00k','h0ok','hooking',
 'bypass','byp4ss','bypass3d','p4ss','pass','pass3d','taffy','t4ffy','taffy1','flag','fl4g','fl4gg',
 'is','1s','iz','th3','the','0nly','only','w4y','way','4nd','and','y0u','you','m3','me0w','meow',
 'ny4n','cat','n3k0','h1dd3n','hidden','s3cr3t','secret','1n','in','n0t','not','4','3','0','1','7',
 'easy','34sy','e4sy','fun','funn','love','l0v3','cute','k4w4i','uwu','0w0','nya','me','1','x',
 'java','j4v4','smali','d3x','dex','apk','and0','android','4ndro1d','native','n4t1v3','nativ3',
 'opaque','0p4qu3','branch','br4nch','route','r0ut3','state','st4t3','check','ch3ck','digest',
 'd1g3st','sha','sha256','hash','h4sh','true','tru3','false','f4ls3','null','v01d','void',
 'welcome','w3lc0me','congrat','c0ngr4tz','win','w1n','success','succ3ss','ok','0k','yes','y3s',
 'blue','blu3','shark','sh4rk','isctf','ctf','2026','2o26','chall','ch4ll','rev','r3v','reverse',
 'one','0ne','two','tw0','three','thr33','door','d00r','open','0p3n','close','cl0s3','key','k3y',
 'magic','m4g1c','xor','x0r','rot','r0t','byte','byt3','b','a','z','q','p','t','s','r','n','m',
 'h4x','hax','h4ck','hack','cr4ck','crack','shell','sh3ll','root','r00t','god','g0d','gg','ez',
]
# unique
words = list(dict.fromkeys(words))

def variants(w):
    out = {w, w.capitalize(), w.upper()}
    return [x for x in out if x]

W = []
for w in words:
    for v in variants(w):
        W.append(v)
W = list(dict.fromkeys(W))
print('vocab', len(W), file=sys.stderr)

def check(s):
    if len(s) != 25:
        return None
    if hashlib.sha256(s.encode()).digest() == TARGET:
        return s
    return None

# rollingCheck constraint (fast pre-filter, 1 byte) - optional
def rolling_ok(s):
    b = s.encode()
    cursor, value, guard = 5, 55, 38177486
    def stir(x, y):
        z = (((73244475 * y) & 0xffffffff) ^ x)
        z = ((z << 9) | (z >> 23)) & 0xffffffff
        z = (z + 2135587861) & 0xffffffff
        return (z >> 16) ^ z
    while cursor < len(b) - 1:
        value = ((value << 3) | (value >> 5)) & 255
        value = ((cursor * 7) + (value ^ b[cursor])) & 255
        guard = stir(guard, value + cursor)
        cursor += 1
        if (guard * guard + guard) & 1:   # opaqueEven -> phase 34 else 85
            value ^= 165
    return (value ^ 167) == 112

found = []
count = 0
WORDS_BY_LEN = {}
for w in W:
    WORDS_BY_LEN.setdefault(len(w), []).append(w)
LENS = sorted(WORDS_BY_LEN)

def walk(prefix, used):
    """prefix is the payload so far (no leading underscore)."""
    global count
    L = len(prefix)
    if L in (18, 19):
        cands = ['ISCTF{' + prefix + '}'] if L == 18 else ['ISCTF{' + prefix]
        for s in cands:
            count += 1
            if check(s):
                found.append(s)
                print('FOUND', s, 'rolling', rolling_ok(s), flush=True)
    if used >= 6 or L >= 19:
        return
    for lw in LENS:
        nl = L + 1 + lw
        if nl > 19:
            break
        for w in WORDS_BY_LEN[lw]:
            walk(prefix + '_' + w, used + 1)

for w in W:
    walk(w, 1)
print('total tried', count, 'found', found)
