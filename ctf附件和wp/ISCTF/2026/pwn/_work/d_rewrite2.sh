#!/bin/bash
cd $HOME/isctf_pwn/rewrite
objdump -d -M intel --no-show-raw-insn rewrite | sed -n '400,800p'
echo "==== data 402000-402100 ===="
objdump -s -j .rodata rewrite
echo "==== .data/.bss ===="
nm -n rewrite | tail -30