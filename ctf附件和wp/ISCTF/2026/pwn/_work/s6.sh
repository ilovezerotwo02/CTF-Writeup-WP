#!/bin/bash
cd $HOME/isctf_pwn/show_me
objdump -d -M intel --no-show-raw-insn pwn | sed -n '/<init>:/,/<_fini>:/p'
echo "########## rodata"
objdump -s -j .rodata pwn