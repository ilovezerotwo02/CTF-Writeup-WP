import numpy as np, wave, sys
try:
    from PIL import Image
    HAVE_PIL=True
except ImportError:
    HAVE_PIL=False
print("PIL", HAVE_PIL)
w=wave.open('/home/zerotwo/isctf4/vs/out.wav','rb')
raw=w.readframes(w.getnframes())
a=np.frombuffer(raw,dtype='<i2').astype(np.float32).reshape(-1,2)
np.save('/home/zerotwo/isctf4/vs/audio.npy', a)
print("saved audio.npy", a.shape)

def spec(x, nfft=1024, hop=512, name='s.png', fmax=24000):
    n=(len(x)-nfft)//hop
    win=np.hanning(nfft).astype(np.float32)
    idx=np.arange(nfft)[None,:]+hop*np.arange(n)[:,None]
    frames=x[idx]*win
    S=np.abs(np.fft.rfft(frames,axis=1))
    S=20*np.log10(S+1e-6)
    S=np.clip(S, S.max()-80, S.max())
    S=(S-S.min())/(S.max()-S.min())*255
    img=S.T[::-1].astype(np.uint8)
    Image.fromarray(img).save(name)
    print("wrote",name,img.shape)

if HAVE_PIL:
    L=a[:48000*20,0]/32768.0
    spec(L, 1024, 512, '/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/an_L_20s.png')
    R=a[:48000*20,1]/32768.0
    spec(R, 1024, 512, '/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/an_R_20s.png')
