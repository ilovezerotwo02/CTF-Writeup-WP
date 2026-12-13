set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x40148e
commands
 silent
 printf "CHACHA_KEY\n"
 x/32bx $rsp+0xc0
 printf "NONCE\n"
 x/12bx $rsp+0x6a8
 printf "CT\n"
 x/53bx $rsp+0x6b8
 continue
end
break *0x401520
commands
 silent
 printf "OUTPUT\n"
 x/53bx $rsp+0x16a0
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
quit
