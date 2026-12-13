set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013b0
commands
 silent
 printf "STATE_C=%08x\n",*(unsigned int*)0x4080ac
 continue
end
break *0x4013ca
commands
 silent
 printf "TRACE\n"
 x/32bx $rsp+0x60
 continue
end
run 3fae23bffe595632d279109ae922514c5ba4217d0436fdbae593413b906e06d0
quit
