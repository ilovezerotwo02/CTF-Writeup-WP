set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x401443
commands
 silent
 printf "SECOND HMAC ARGS\n"
 printf "rdi=%p rsi=%d rdx=%p rcx=%p r8=%p\n",$rdi,$rsi,$rdx,$rcx,$r8
 x/1088bx $rdi
 x/64bx $rdx
 continue
end
break *0x401520
commands
 silent
 printf "AFTER CHACHA\n"
 x/64bx $rsp+0x16a0
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
