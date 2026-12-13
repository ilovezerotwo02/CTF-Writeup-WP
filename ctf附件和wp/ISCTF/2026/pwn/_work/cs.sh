#!/bin/bash
W=$HOME/isctf_pwn
cd $W
for f in registry/chal rewrite/rewrite show_me/pwn offset/pwn edgeecho/attachment; do
  echo "==== $f ===="
  ~/pwn/venv/bin/python3 - "$f" <<'PY'
import sys
from pwn import ELF, context
context.log_level='error'
p=sys.argv[1]
e=ELF(p, checksec=False)
print(e.checksec())
PY
done
echo "==== alias ===="
type pwn-venv 2>/dev/null; ls -d ~/pwn-venv 2>/dev/null; grep -rn "pwn-venv" ~/.bashrc ~/.profile 2>/dev/null