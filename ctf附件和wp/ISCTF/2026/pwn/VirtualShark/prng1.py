import pickle, json, random as pyrand
import numpy as np

st, chunks = pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
J = json.loads(st)
order = J['order']; N = len(order)
print("chunk_size", J['chunk_size'], "delay_ms", J['delay_ms'], "N", N)
print("order[:12]", order[:12])
print("is perm:", sorted(order) == list(range(N)))
print("chunk body lens:", sorted(set(len(v) for v in chunks.values())))
print("total body:", sum(len(v) for v in chunks.values()))

SEED = 0x51A7C3D1
res = []

def check(name, a):
    a = list(a)
    if len(a) < N: return
    a = a[:N]
    if a == order:
        res.append(name); print("!!!! MATCH:", name)
    else:
        fm = next((i for i,(x,y) in enumerate(zip(a,order)) if x!=y), None)
        pm = sum(1 for x,y in zip(a,order) if x==y)
        print("  -", name, "firstmismatch", fm, "posmatch", pm)

# ---- python random ----
r = pyrand.Random(SEED); a = list(range(N)); r.shuffle(a); check("py random.shuffle", a)
r = pyrand.Random(SEED); a = r.sample(range(N), N); check("py random.sample", a)
r = pyrand.Random(SEED); a = list(range(N)); 
for i in range(N-1,0,-1):
    j = r.getrandbits(32) % (i+1); a[i],a[j] = a[j],a[i]
check("py getrandbits(32)%(i+1) FY", a)
r = pyrand.Random(SEED); a = list(range(N))
for i in range(N-1,0,-1):
    j = r.randrange(i+1); a[i],a[j] = a[j],a[i]
check("py randrange FY", a)
r = pyrand.Random(SEED); check("py random()*N ints", [int(r.random()*N) for _ in range(N)])
r = pyrand.Random(SEED); check("py randint(0,N-1)", [r.randint(0,N-1) for _ in range(N)])
r = pyrand.Random(SEED); check("py choices", r.choices(range(N), k=N))
# python random.seed with bytes? skip
# reversed
r = pyrand.Random(SEED); a = list(range(N)); r.shuffle(a); check("py shuffle reversed", a[::-1])

# ---- numpy ----
for nm, gen in (
    ("np RandomState.permutation", lambda: np.random.RandomState(SEED).permutation(N)),
    ("np RandomState.shuffle", lambda: (lambda a: (np.random.RandomState(SEED).shuffle(a), a)[1])(np.arange(N))),
    ("np default_rng.permutation", lambda: np.random.default_rng(SEED).permutation(N)),
    ("np RandomState.randint", lambda: np.random.RandomState(SEED).randint(0,N,N)),
):
    try:
        a = gen()
        check(nm, list(np.asarray(a)))
    except Exception as e:
        print("  !", nm, e)

# ---- C++ std::shuffle (libstdc++ uniform_int_distribution) approximation via mt19937 ----
def mt19937_stream(seed, n):
    # emulate std::mt19937 seeding per standard: state[i] = 1812433253*(state[i-1]^(state[i-1]>>30))+i
    mt = [0]*624
    mt[0] = seed & 0xFFFFFFFF
    for i in range(1,624):
        mt[i] = (1812433253*(mt[i-1] ^ (mt[i-1] >> 30)) + i) & 0xFFFFFFFF
    idx = 624
    out = []
    def twist():
        nonlocal mt, idx
        for i in range(624):
            y = (mt[i] & 0x80000000) | (mt[(i+1)%624] & 0x7FFFFFFF)
            v = mt[(i+397)%624] ^ (y >> 1)
            if y & 1: v ^= 0x9908B0DF
            mt[i] = v
        idx = 0
    while len(out) < n:
        if idx >= 624: twist()
        y = mt[idx]; idx += 1
        y ^= (y >> 11); y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000; y ^= (y >> 18)
        out.append(y & 0xFFFFFFFF)
    return out

mtv = mt19937_stream(SEED, 3000)
a = list(range(N))
k = 0
for i in range(N-1,0,-1):
    j = mtv[k] % (i+1); k += 1; a[i],a[j] = a[j],a[i]
check("c++ mt19937 FY", a)
a = list(range(N))
k = 0
for i in range(1,N):
    j = mtv[k] % (i+1); k += 1; a[i],a[j] = a[j],a[i]
check("c++ mt19937 FY fwd", a)

# ---- glibc rand ----
def glibc_stream(seed, n):
    stt = [0]*34
    stt[0] = seed & 0xFFFFFFFF
    for i in range(1,31):
        stt[i] = (16807*stt[i-1]) % 2147483647
        if stt[i] < 0: stt[i] += 2147483647
    for i in range(31,34):
        stt[i] = stt[i-31]
    out = []
    fidx = 34
    for _ in range(n):
        v = (stt[(fidx-31)%34] + stt[(fidx-3)%34]) & 0xFFFFFFFF
        stt[fidx%34] = v
        fidx += 1
        out.append((v >> 1) & 0x7FFFFFFF)
    return out
gv = glibc_stream(SEED, 4000)
a = list(range(N)); k=0
for i in range(N-1,0,-1):
    j = gv[k] % (i+1); k+=1; a[i],a[j]=a[j],a[i]
check("glibc rand_add FY", a)
# glibc rand() as (v>>1) but j = rand()/(RAND_MAX+1)*(i+1)
a = list(range(N)); k=0
for i in range(N-1,0,-1):
    j = int(gv[k]/2147483648.0*(i+1)); k+=1; a[i],a[j]=a[j],a[i]
check("glibc rand_add float FY", a)
# simple LCG rand() = (s=s*1103515245+12345)&0x7fffffff
lv=[]; s=SEED
for _ in range(4000):
    s=(s*1103515245+12345)&0x7FFFFFFF; lv.append(s)
a=list(range(N)); k=0
for i in range(N-1,0,-1):
    j=lv[k]%(i+1); k+=1; a[i],a[j]=a[j],a[i]
check("lcg1103515245 FY", a)
a=list(range(N)); k=0
for i in range(N-1,0,-1):
    j=lv[k]%(i+1); k+=1; a[i],a[j]=a[j],a[i]
check("lcg1103515245 FY dup", a)

# xorshift32
def xs32(seed,n):
    x=seed&0xFFFFFFFF; o=[]
    for _ in range(n):
        x^=(x<<13)&0xFFFFFFFF; x^=x>>17; x^=(x<<5)&0xFFFFFFFF; x&=0xFFFFFFFF; o.append(x)
    return o
xv=xs32(SEED,4000)
a=list(range(N)); k=0
for i in range(N-1,0,-1):
    j=xv[k]%(i+1); k+=1; a[i],a[j]=a[j],a[i]
check("xorshift32 FY", a)

# sorted-by-prng
out = pyrand.Random(SEED)
check("sorted by py random()", [i for i,_ in sorted(enumerate([out.random() for _ in range(N)]), key=lambda t:t[1])])
check("order.argsort of mt", list(np.argsort(np.array(mtv[:N],dtype=np.uint64))))
check("order.argsort of np randint", list(np.argsort(np.random.RandomState(SEED).randint(0,2**31,N))))

print("MATCHES:", res)
