set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4014b5
commands
 silent
 printf "KEY1\n"
 x/32bx $rsp+0xc0
 printf "NONCE1\n"
 x/12bx $rsi
 printf "COUNTER1=%d LEN1=%d\n",$edx,$ecx
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
