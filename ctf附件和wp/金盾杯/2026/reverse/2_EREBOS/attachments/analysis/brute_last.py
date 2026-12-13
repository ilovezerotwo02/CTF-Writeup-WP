import sys,time
from pathlib import Path
sys.path.insert(0,r'D:\桌面\EREBOS\analysis')
from emu_spn import run,ROOT
T=(ROOT/'target.bin').read_bytes()
for i in range(256):
 t=bytes(31)+bytes([i])
 st=time.time(); a,b,c=run(t)
 print(i,hex(c[0xac]),b[:32].hex(),b[:32]==T,'time',round(time.time()-st,2),flush=True)
 if b[:32]==T:
  print('FOUND_LAST',i,flush=True); break
