set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x403000
commands
 silent
 printf "SEED_END_STATE=%016lx\n", $rbx
 printf "SEED_END_COUNTER=%08x\n", *(unsigned int*)0x4080ac
 quit
end
run 0000000000000000000000000000000000000000000000000000000000000000
