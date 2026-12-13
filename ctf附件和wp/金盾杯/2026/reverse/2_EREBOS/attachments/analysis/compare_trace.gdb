set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4014c9
commands
 silent
 printf "HMAC_RESULT\n"
 x/32bx $rsp+0x60
 printf "TARGET\n"
 x/32bx $rsp+0x40
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
