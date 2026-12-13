#!/bin/bash
source ~/pwn/venv/bin/activate
cd $HOME/isctf_pwn/offset
echo "===== program headers / bss"
readelf -lW pwn | egrep 'LOAD|GNU_RELRO|GNU_STACK'
readelf -SW pwn | egrep '\.bss|\.data|\.got'
echo "===== syscall bytes?"
objdump -d pwn | grep -c syscall
echo "===== ROPgadget"
ROPgadget --binary pwn --only 'pop|ret|leave|call|jmp' 2>/dev/null | head -60
echo "===== show_me libc version"
cd $HOME/isctf_pwn/show_me
strings -a libc.so.6 | egrep '^GNU C Library|release version' | head -5
readelf -d libc.so.6 | head -5
ls -l libc.so.6 ld-linux-x86-64.so.2
echo "===== offset libc version"
cd $HOME/isctf_pwn/offset
strings -a libc.so.6 | egrep '^GNU C Library|release version' | head -5