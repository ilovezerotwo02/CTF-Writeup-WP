#!/bin/bash
cd $HOME/isctf_pwn
echo "########## edgeecho functions"
objdump -d -M intel --no-show-raw-insn edgeecho/attachment | sed -n '/<main>:/,/^$/p'
echo "---- edgec_dispatch/hello/query/render/sync/trace/validate/read_exact ----"
objdump -d -M intel --no-show-raw-insn edgeecho/attachment | sed -n '/<edgec_dispatch>:/,/<_fini>:/p'
echo "########## rodata edgeecho"
objdump -s -j .rodata edgeecho/attachment
echo "########## sections"
readelf -SW edgeecho/attachment | grep -E "bss|data|got"