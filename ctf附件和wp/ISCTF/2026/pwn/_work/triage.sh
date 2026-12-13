#!/bin/bash
set -u
W=$HOME/isctf_pwn
rm -rf $W; mkdir -p $W
SRC="/mnt/d/桌面/笔记/src/isctf/pwn"
cp -a "$SRC/Registry Audit/Registry Audit-附件" "$W/registry"
cp -a "$SRC/rewrite/rewrite" "$W/rewrite"
cp -a "$SRC/show_me/showme-attachment" "$W/show_me"
cp -a "$SRC/偏移的路径/attachment" "$W/offset"
cp -a "$SRC/边缘回声/edgeecho-attachment" "$W/edgeecho"
chmod -R +x $W
find $W -type f | sort
for f in "$W/registry/chal" "$W/rewrite/rewrite" "$W/show_me/pwn" "$W/offset/pwn" "$W/edgeecho/attachment"; do
  echo "############ $f"
  file -b "$f"
  ~/pwn/venv/bin/python3 - "$f" <<'PY'
import sys
from pwn import ELF
p=sys.argv[1]
try:
    e=ELF(p, checksec=False)
    print("arch",e.arch,"bits",e.bits,"pie",e.pie,"nx",e.nx,"canary",e.canary,"relro",e.relro,"static",e.static)
except Exception as ex:
    print("ERR",ex)
PY
done