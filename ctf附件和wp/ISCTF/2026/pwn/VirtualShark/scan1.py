import numpy as np, re, itertools, struct, zlib

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.int32)
L=a[:,0].astype(np.int32); R=a[:,1].astype(np.int32)
D=(L-R).astype(np.int32); S=((L+R)>>1).astype(np.int32)

MAGICS=[b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'\x7fELF',b'GIF8',b'RIFF',b'\xff\xd8\xff']
def scan_bytes(name, buf):
    hits=[]
    for m in MAGICS:
        i=buf.find(m)
        if i>=0: hits.append((m,i))
    if hits: print("  BYTES HIT", name, hits)
    return hits

def bits_of(x, bit):
    return ((x>>bit)&1).astype(np.uint8)

def pack_bits(b, order='msb', phase=0):
    b=b[phase:]
    n=len(b)//8*8
    b=b[:n].reshape(-1,8)
    if order=='msb':
        w=(b.astype(np.uint16)<<np.arange(7,-1,-1)).sum(1)
    else:
        w=(b.astype(np.uint16)<<np.arange(0,8)).sum(1)
    return w.astype(np.uint8).tobytes()

print("=== direct bit-plane ASCII scan ===")
found=False
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    for bit in range(0,6):
        b=bits_of(x,bit)
        for order in ('msb','lsb'):
            for ph in range(8):
                buf=pack_bits(b,order,ph)
                h=scan_bytes("%s bit%d %s ph%d"%(nm,bit,order,ph), buf)
                if h: found=True
print("direct scan found:", found)

print("=== normal (non-differential) LSB planes as bytes, check printable fraction ===")
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    for bit in range(0,4):
        buf=pack_bits(bits_of(x,bit),'msb',0)
        pr=sum(1 for c in buf[:200000] if 32<=c<127)/200000
        print("  %s bit%d printable=%.3f"%(nm,bit,pr))

print("=== D band analysis ===")
sr=48000
Df=D.astype(np.float32)/32768.0
# band-pass via FFT filtering
def bp(x, lo, hi):
    n=len(x); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/sr)
    X[(f<lo)|(f>hi)]=0
    return np.fft.irfft(X,n).astype(np.float32)
Dbp=bp(Df, 80, 700)
env=np.abs(Dbp)
# symbol rate: FFT of envelope, averaged over blocks
nfft=4096
nb=len(env)//nfft
E=env[:nb*nfft].reshape(nb,nfft)
E=E-E.mean(1,keepdims=True)
FE=np.abs(np.fft.rfft(E,axis=1)).mean(0)
fE=np.fft.rfftfreq(nfft,1/sr)
top=np.argsort(FE)[::-1][:15]
print("envelope spectrum peaks (Hz, mag):")
for i in sorted(top): print("   %.2f Hz  %.1f"%(fE[i],FE[i]))
# instantaneous frequency of Dbp via analytic signal
Z=np.fft.fft(Dbp)
h=np.zeros(len(Z)); h[0]=1
if len(Z)%2==0: h[1:len(Z)//2]=2; h[len(Z)//2]=1
else: h[1:(len(Z)+1)//2]=2
an=np.fft.ifft(Z*h)
inst=np.diff(np.unwrap(np.angle(an)))*sr/(2*np.pi)
print("inst freq: mean %.1f std %.1f"%(inst.mean(), inst.std()))
h2,edges=np.histogram(inst,bins=60,range=(0,1200))
for i in range(0,60,2): print("   %4.0f-%4.0f: %d"%(edges[i],edges[i+1],h2[i]))
