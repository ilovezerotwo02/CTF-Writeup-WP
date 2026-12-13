import sys,time,pickle
from pathlib import Path
sys.path.insert(0,r'D:\桌面\EREBOS\analysis')
import emu_spn as E
from emu_spn import uc,call,STATE,ROOT,STACK
T=(ROOT/'target.bin').read_bytes()
states={}
for i in range(256):
 t=bytes(31)+bytes([i])
 uc.mem_write(STATE,bytes(0x1080b0))
 call(0x402e80,[STATE,STACK+0x100000])
 states[i]=bytes(uc.mem_read(STATE,0x1080b0))
print('states built',flush=True)
Path(r'D:\桌面\EREBOS\analysis\states.pkl').write_bytes(pickle.dumps(states))
for i in range(256):
 uc.mem_write(STATE,states[i]); st=time.time()
 call(0x403ca0,[STATE,STACK+0x100000,STACK+0x200000,STACK+0x300000,STACK+0x380000])
 out=bytes(uc.mem_read(STACK+0x380000,0x440))
 print(i,hex(__import__('struct').unpack('<I',states[i][0xac:0xb0])[0]),out[:32].hex(),out[:32]==T,round(time.time()-st,2),flush=True)
 if out[:32]==T:
  print('FOUND_LAST',i,flush=True);break
