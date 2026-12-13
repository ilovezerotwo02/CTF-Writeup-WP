#!/bin/bash
cd $HOME/isctf_pwn/offset
echo "===== sections"
readelf -S pwn | egrep 'text|rodata|data|bss|init|plt'
echo "===== all text disasm"
objdump -d -M intel --no-show-raw-insn pwn | sed -n '1,400p'