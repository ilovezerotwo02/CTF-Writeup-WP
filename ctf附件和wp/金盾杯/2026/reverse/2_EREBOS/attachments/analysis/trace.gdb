set pagination off
set confirm off
set debuginfod enabled off
file /mnt/d/桌面/EREBOS/__triage_extract__/src/erebos/loom
break *0x4013ab
commands
 silent
 printf "AFTER_KDF\n"
 x/32bx $rsp+0x20
 continue
end
break *0x4014b5
commands
 silent
 printf "AES_HASHED_TICKET\n"
 x/32bx $rsp+0x60
 printf "AES_HASHED_TARGET\n"
 x/32bx $rsp+0x80
 printf "LOADED_TARGET\n"
 x/32bx $rsp+0x40
 printf "VAULT_HEADER\n"
 x/24bx $rsp+0x6a0
 continue
end
break *0x40151b
commands
 silent
 printf "AFTER_DECRYPT\n"
 x/32bx $rsp+0xe0
 printf "VAULT_CIPHERTEXT\n"
 x/53bx $rsp+0x6b8
 continue
end
run 0000000000000000000000000000000000000000000000000000000000000000
printf "CHACHA_OUTPUT\n"
x/80bx $rsp+0x16a0
quit
