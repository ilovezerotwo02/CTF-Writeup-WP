#!/bin/bash
cd $HOME/isctf_pwn
for f in edgeecho/attachment rewrite/rewrite offset/pwn; do
echo "##################### $f"
echo "--- strings ---"
strings -n 6 "$f" | grep -v -E "^(GLIBC|GCC|__|_ITM|libc|gmon|frame_dummy|deregister)" | head -60
echo "--- funcs ---"
nm -C "$f" 2>/dev/null | grep " [TtWw] " | head -40
done