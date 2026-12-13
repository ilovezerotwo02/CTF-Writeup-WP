set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x401443
commands
 silent
 printf "HMAC2 keylen=%d msglen=%d\n",$rsi,$rdx
 printf "KEY\n"
 x/172bx $rdi
 printf "MSG\n"
 x/53bx $rdx
 continue
end
break *0x401520
commands
 silent
 printf "CHACHA\n"
 x/53bx $rsp+0x16a0
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
