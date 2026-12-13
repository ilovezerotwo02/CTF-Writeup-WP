#!/bin/bash
source ~/pwn/venv/bin/activate
cd $HOME/isctf_pwn/offset
echo "===== dyn"
readelf -dW pwn
echo "===== gadget full"
ROPgadget --binary pwn 2>/dev/null
echo "===== byte scan pop rsi/rdx/syscall/int80"
objdump -s -j .text pwn | tail -20