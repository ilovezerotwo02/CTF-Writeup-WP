set pagination off
set confirm off
break *0x40138b
run
printf "=== AT 0x40138b ===\n"
printf "RBP=%p RSP=%p\n", $rbp, $rsp
printf "buf(rbp-0x50)=%p saved_rbp=%p ret=%p\n", $rbp-0x50, *(void**)$rbp, *(void**)($rbp+8)
x/24gx $rbp-0x60
quit