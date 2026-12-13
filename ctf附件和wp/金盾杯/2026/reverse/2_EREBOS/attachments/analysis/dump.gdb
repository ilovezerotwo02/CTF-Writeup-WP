set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013b0
commands
 silent
 dump binary memory /mnt/d/桌面/EREBOS/analysis/msg.bin $rsp+0x60 $rsp+0x6a0
 dump binary memory /mnt/d/桌面/EREBOS/analysis/key.bin $rsp+0x20 $rsp+0x40
 printf "DUMPED\n"
 quit
end
run 0000000000000000000000000000000000000000000000000000000000000000
