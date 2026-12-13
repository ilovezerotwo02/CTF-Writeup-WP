set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x404590
commands
 silent
 printf "KEY\n"
 x/32bx $rdi
 printf "NONCE\n"
 x/12bx $rsi
 printf "COUNTER=%d LEN=%d\n",$rdx,$rcx
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
