#!/bin/bash
source ~/pwn/venv/bin/activate
cd $HOME/isctf_pwn/offset
echo "===== seccomp dump"
echo | seccomp-tools dump ./pwn 2>&1 | head -40
echo "===== run plain"
printf 'AAAA' | timeout 3 ./pwn; echo "rc=$?"