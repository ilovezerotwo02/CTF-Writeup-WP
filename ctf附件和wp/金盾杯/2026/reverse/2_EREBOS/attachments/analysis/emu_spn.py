import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE
from unicorn.x86_const import *
ROOT=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\__triage_extract__\src\erebos')
BLOB=(ROOT/'loom').read_bytes()
STATE=0x4080c0; STACK=0x70000000; STACK_SIZE=0x400000; SENT=0x60000000
uc=Uc(UC_ARCH_X86,UC_MODE_64)
# map all ELF LOAD segments
segs=[(0x400000,0,0x7a8),(0x401000,0x1000,0x37d1),(0x405000,0x5000,0x16cc),(0x407000,0x6d70,0x1083e0)]
for va,off,sz in segs:
 uc.mem_map(va//0x1000*0x1000,(sz+0xfff)//0x1000*0x1000)
 uc.mem_write(va,BLOB[off:off+sz])
uc.mem_map(0x510000,0x20000)
uc.mem_map(STACK,STACK_SIZE)
uc.mem_map(SENT,0x1000)

def ret_hook(uc,addr,size,user):
 if addr==SENT:
  uc.emu_stop(); return
 # Emulate external PLT calls without libc.
 if addr in (0x401030,0x401040,0x401050,0x401060,0x401070,0x401080,0x401090,0x4010a0,0x4010b0,0x4010c0,0x4010d0):
  rsp=uc.reg_read(UC_X86_REG_RSP); ret=struct.unpack('<Q',bytes(uc.mem_read(rsp,8)))[0]
  uc.reg_write(UC_X86_REG_RSP,rsp+8)
  if addr==0x4010c0:
   rdi=uc.reg_read(UC_X86_REG_RDI); rsi=uc.reg_read(UC_X86_REG_RSI); rdx=uc.reg_read(UC_X86_REG_RDX)
   uc.mem_write(rdi,bytes(uc.mem_read(rsi,rdx))); uc.reg_write(UC_X86_REG_RAX,rdi)
  elif addr==0x401070:
   rdi=uc.reg_read(UC_X86_REG_RDI); rsi=uc.reg_read(UC_X86_REG_RSI); rdx=uc.reg_read(UC_X86_REG_RDX)
   uc.mem_write(rdi,bytes([rsi&255])*rdx); uc.reg_write(UC_X86_REG_RAX,rdi)
  uc.reg_write(UC_X86_REG_RIP,ret)
uc.hook_add(UC_HOOK_CODE,ret_hook)

def memcpy(uc,rdi,rsi,rdx):
 b=bytes(uc.mem_read(rsi,rdx)); uc.mem_write(rdi,b); uc.reg_write(UC_X86_REG_RAX,rdi); return True
def memset(uc,rdi,rsi,rdx):
 uc.mem_write(rdi,bytes([rsi&255])*rdx); uc.reg_write(UC_X86_REG_RAX,rdi); return True
def call(addr,args):
 rsp=STACK+STACK_SIZE-0x1000
 uc.mem_write(rsp,struct.pack('<Q',SENT))
 regs=[UC_X86_REG_RDI,UC_X86_REG_RSI,UC_X86_REG_RDX,UC_X86_REG_RCX,UC_X86_REG_R8,UC_X86_REG_R9]
 for r,v in zip(regs,args): uc.reg_write(r,v&0xffffffffffffffff)
 uc.reg_write(UC_X86_REG_RSP,rsp)
 uc.emu_start(addr,SENT,count=200000000)
 return uc.reg_read(UC_X86_REG_RAX)

def run(ticket):
 uc.mem_write(0x408000,bytes(0x1080c0))
 call(0x402e80,[STATE,STACK+0x100000])
 trace=STACK+0x200000; tmp=STACK+0x300000; tmp2=STACK+0x380000
 uc.mem_write(STACK+0x100000,ticket)
 call(0x403ca0,[STATE,STACK+0x100000,trace,tmp,tmp2])
 return bytes(uc.mem_read(tmp,0x440)),bytes(uc.mem_read(tmp2,0x440)),bytes(uc.mem_read(STATE,0x100))
if __name__=='__main__':
 t=bytes(32); a,b,c=run(t)
 print('tmp',a[:64].hex()); print('trace',b[:64].hex()); print('state',c[:32].hex())
 print('target', (ROOT/'target.bin').read_bytes().hex())
 import hashlib
 msg=a+b[:32]+bytes(416)+bytes(32)
 print('D',hashlib.sha256(a).hexdigest())
 print('H',hashlib.sha256(b'LOOM/mac/v1'+bytes(64)+msg).hexdigest())
 print('sha256(msg)',hashlib.sha256(msg).hexdigest())
