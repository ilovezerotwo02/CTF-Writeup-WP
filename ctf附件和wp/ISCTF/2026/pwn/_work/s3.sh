#!/bin/bash
cd $HOME/isctf_pwn
objdump -d -M intel --no-show-raw-insn edgeecho/attachment | sed -n '/<edgec_sync>:/,/<_fini>:/p'
echo "########## g_handlers"
objdump -s -j .data -j .data.rel.ro edgeecho/attachment 2>/dev/null
readelf -x .data edgeecho/attachment 2>/dev/null
readelf -x .rodata edgeecho/attachment | head -40