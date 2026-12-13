set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013b0
commands
 silent
 printf "C=%08x A=%08x B=%d\n", *(unsigned int*)0x4080ac, *(unsigned int*)0x408080, *(unsigned int*)0x408084
 x/32bx 0x4080c0
 quit
end
run 0000000000000000000000000000000000000000000000000000000000000000
