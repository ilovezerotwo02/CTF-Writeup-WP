set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013b0
commands
 silent
 dump binary memory /mnt/d/桌面/EREBOS/analysis/state_zero.bin 0x408000 0x510150
 printf "DUMPED\n"
 quit
end
run 0000000000000000000000000000000000000000000000000000000000000000
