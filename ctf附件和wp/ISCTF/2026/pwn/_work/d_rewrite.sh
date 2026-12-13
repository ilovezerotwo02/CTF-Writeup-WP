#!/bin/bash
cd $HOME/isctf_pwn/rewrite
objdump -d -M intel --no-show-raw-insn rewrite | sed -n '1,400p'