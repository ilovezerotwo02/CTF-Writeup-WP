import numpy as np, zlib, struct

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.float32)/32768.0
L=a[:,0]; R=a[:,1]; S=(L+R)/2; D=L-R
sr=48000
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    print(nm,"rms=%.4f peak=%.4f"%(np.sqrt((x**2).mean()), np.abs(x).max()))
print("corr(D,S)=%.3f"%np.corrcoef(D[:2900000],S[:2900000])[0,1])
# energy ratio over 1s blocks
for s in range(0,20):
    i=s*sr; j=(s+1)*sr
    eL=np.sqrt((L[i:j]**2).mean()); eR=np.sqrt((R[i:j]**2).mean()); eD=np.sqrt((D[i:j]**2).mean())
    print("s=%2d rmsL=%.3f rmsR=%.3f rmsD=%.3f ratio D/L=%.3f"%(s,eL,eR,eD, eD/(eL+1e-9)))
