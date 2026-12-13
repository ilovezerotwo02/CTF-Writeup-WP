#!/bin/bash
cd $HOME/isctf_pwn
echo "########## offset/pwn full"
objdump -d -M intel --no-show-raw-insn offset/pwn | sed -n '/<init>:/,/<_fini>:/p'
echo "########## rodata"
objdump -s -j .rodata offset/pwn