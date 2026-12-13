set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x401458
commands
 silent
 printf "BEFORE HMAC rsi=%d rdx=%p rdi=%p\n", $rsi, $rdx, $rdi
 x/160bx $rdi
 x/108bx $rdx
 x/i $pc
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
