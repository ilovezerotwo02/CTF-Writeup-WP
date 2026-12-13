set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/jdxab/reverse/2_EREBOS/attachments/__triage_extract__/src/erebos/loom
break *0x4013ca
commands
 silent
 dump binary memory /tmp/erebos_out.bin $rsp+0x60 $rsp+0x80
 quit
end
run INPUT
