#!/bin/bash
cd $HOME/isctf_pwn/offset
echo "===== offset main/go/do/shellcode"
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<main>:/,/^$/p'
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<do>:/,/^$/p'
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<go>:/,/^$/p'
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<shellcode>:/,/^$/p'
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<init>:/,/^$/p'
echo "===== show_me libc"
cd $HOME/isctf_pwn/show_me
./libc.so.6 2>&1 | head -3
echo "===== edgeecho main"
cd $HOME/isctf_pwn/edgeecho
objdump -d -M intel --no-show-raw-insn attachment | sed -n '/<main>:/,/^$/p'
objdump -d -M intel --no-show-raw-insn attachment | sed -n '/edgec_trace>:/,/^$/p'