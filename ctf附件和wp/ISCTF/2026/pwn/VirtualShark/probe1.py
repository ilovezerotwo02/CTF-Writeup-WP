import numpy as np, re, collections

raw=open('/home/zerotwo/isctf4/vs/out.wav','rb').read()
print("len", len(raw))
# strings
ss=re.findall(rb'[ -~]{6,}', raw)
print("num ascii runs >=6:", len(ss))
print(collections.Counter([s[:20] for s in ss]).most_common(15))
print("ISCTF in wav:", raw.find(b'ISCTF'), "flag{:", raw.find(b'flag{'))

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.int32)
n=len(a)
# tail analysis
tail=a[8991776:]
print("tail len", len(tail), "all zero?", (tail==0).all(), "nonzero count", int((tail!=0).sum()))
nz=np.nonzero(tail.any(axis=1))[0]
print("tail first nonzero idx", nz[:5] if len(nz) else None)
head=a[:11650]
print("head all zero?", (head==0).all())
# gather zero runs at sample granularity
z=(a==0).all(axis=1)
runs=[]; c=z[0]; l=1; st=0
for i in range(1,len(z)):
    if z[i]==c: l+=1
    else:
        runs.append((bool(c), st, l)); c=z[i]; st=i; l=1
runs.append((bool(c), st, l))
long=[r for r in runs if r[0] and r[2]>1000]
print("zero runs >1000 samples:", len(long))
for r in long[:20]: print("   start=%d len=%d (%.3fs)"%(r[1],r[2],r[2]/48000))
print("total zero samples", int(z.sum()), "of", n)
