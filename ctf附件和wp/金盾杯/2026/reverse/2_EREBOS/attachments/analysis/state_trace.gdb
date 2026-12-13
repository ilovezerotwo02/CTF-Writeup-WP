set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013ab
commands
 silent
 printf "STATE_PTR=%p TICKET_PTR=%p\n", $rdi, $rsi
 x/32bx $rsi
 continue
end
break *0x404360
commands
 silent
 printf "SHA len=%d input=%p output=%p\n", $rsi, $rdi, $rdx
 x/32bx $rdi
 x/32bx $rdi+32
 x/32bx $rdi+64
 x/32bx $rdi+96
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
