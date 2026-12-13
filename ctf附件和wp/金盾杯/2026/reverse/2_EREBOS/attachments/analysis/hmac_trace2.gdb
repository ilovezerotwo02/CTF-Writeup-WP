set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4043c0
commands
 silent
 printf "HMAC keylen=%d msglen=%d\n", $rsi, $rdx
 x/64bx $rdi
 x/16bx $rdx
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
