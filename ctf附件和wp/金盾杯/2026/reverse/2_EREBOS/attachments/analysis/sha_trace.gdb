set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x404360
commands
 silent
 printf "SHA_INPUT_LEN=%d\n", $rsi
 x/1088bx $rdi
 printf "SHA_OUTPUT_PTR=%p\n", $rdx
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
