#!/bin/bash
cd $HOME/isctf_pwn
echo "########## offset init_sandbox"
objdump -d -M intel --no-show-raw-insn offset/pwn | sed -n '/<init_sandbox>:/,/<main>:/p'
echo "########## show_me README"
cat show_me/README.txt
echo "########## show_me strings"
strings -n 5 show_me/pwn | grep -v -E "^(GLIBC|GCC|__)" | head -70
echo "########## show_me funcs"
nm show_me/pwn | grep " [Tt] " | head -50
echo "########## registry strings"
strings -n 6 registry/chal | grep -v -E "^(GLIBC|GCC|__)" | head -80
echo "########## sealed.rec"
xxd registry/sealed.rec