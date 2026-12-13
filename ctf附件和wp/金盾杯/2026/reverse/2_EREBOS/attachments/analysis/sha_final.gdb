set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x404260
commands
 silent
 printf "SHA_FINAL in=%p out=%p used=%ld\n",$rdi,$rsi,*(long*)($rdi+0x20)
 x/112bx $rdi+0x28
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
