import numpy as np, wave, sys

w=wave.open('/home/zerotwo/isctf4/vs/out.wav','rb')
print("ch",w.getnchannels(),"rate",w.getframerate(),"frames",w.getnframes(),"width",w.getsampwidth())
raw=w.readframes(w.getnframes())
a=np.frombuffer(raw,dtype='<i2').astype(np.float32)
a=a.reshape(-1,2)
L=a[:,0]; R=a[:,1]
print("dur %.2fs"%(len(L)/48000))
print("L stats", L.min(),L.max(),L.mean(),L.std())
print("R stats", R.min(),R.max(),R.mean(),R.std())
print("identical L/R?", np.array_equal(L,R))
d=L-R
print("L-R std", d.std(), "max", np.abs(d).max())
# block energy over time to find structure
N=4800
n=len(L)//N
env=np.sqrt((L[:n*N].reshape(n,N)**2).mean(axis=1))
print("env len",len(env))
print("env first 40:", np.round(env[:40],1))
print("env percentiles", np.percentile(env,[1,10,50,90,99]))
# silence runs
sil = env < env.max()*0.02
# print run lengths
runs=[]; c=sil[0]; l=1
for v in sil[1:]:
    if v==c: l+=1
    else: runs.append((bool(c),l)); c=v; l=1
runs.append((bool(c),l))
print("num runs",len(runs))
print("longest silence runs (in 0.1s units):", sorted([r for r in runs if r[0]],key=lambda x:-x[1])[:15])
print("longest sound runs:", sorted([r for r in runs if not r[0]],key=lambda x:-x[1])[:15])
