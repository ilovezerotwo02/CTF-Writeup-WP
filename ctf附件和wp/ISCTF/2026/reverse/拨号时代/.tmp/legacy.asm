
.tmp/apk/lib/arm64-v8a/libdial.so:	file format elf64-littleaarch64

Disassembly of section .text:

00000000000149b8 <dial_legacy_open>:
   149b8:      	sub	sp, sp, #0xc0
   149bc:      	stp	x29, x30, [sp, #0x80]
   149c0:      	stp	x24, x23, [sp, #0x90]
   149c4:      	stp	x22, x21, [sp, #0xa0]
   149c8:      	stp	x20, x19, [sp, #0xb0]
   149cc:      	add	x29, sp, #0x80
   149d0:      	mov	x20, x3
   149d4:      	mov	x21, x2
   149d8:      	mov	x19, x0
   149dc:      	bl	0x14c6c <dial_legacy_open+0x2b4>
   149e0:      	movi	v0.2d, #0000000000000000
   149e4:      	stp	q0, q0, [sp]
   149e8:      	stp	q0, q0, [sp, #0x20]
   149ec:      	stp	q0, q0, [sp, #0x40]
   149f0:      	stp	q0, q0, [sp, #0x60]
   149f4:      	cbz	x21, 0x14a30 <dial_legacy_open+0x78>
   149f8:      	ldr	x8, [x19]
   149fc:      	mov	x0, x19
   14a00:      	mov	x1, x21
   14a04:      	ldr	x8, [x8, #0x558]
   14a08:      	blr	x8
   14a0c:      	mov	w23, w0
   14a10:      	cbz	x20, 0x14a38 <dial_legacy_open+0x80>
   14a14:      	ldr	x8, [x19]
   14a18:      	mov	x0, x19
   14a1c:      	mov	x1, x20
   14a20:      	ldr	x8, [x8, #0x558]
   14a24:      	blr	x8
   14a28:      	mov	w24, w0
   14a2c:      	b	0x14a3c <dial_legacy_open+0x84>
   14a30:      	mov	w23, wzr
   14a34:      	cbnz	x20, 0x14a14 <dial_legacy_open+0x5c>
   14a38:      	mov	w24, wzr
   14a3c:      	cmp	w24, #0x40
   14a40:      	mov	w8, #0x40               // =64
   14a44:      	csel	w22, w24, w8, lt
   14a48:      	cbz	w23, 0x14a70 <dial_legacy_open+0xb8>
   14a4c:      	ldr	x9, [x19]
   14a50:      	cmp	w23, #0x40
   14a54:      	add	x4, sp, #0x40
   14a58:      	csel	w3, w23, w8, lt
   14a5c:      	mov	x0, x19
   14a60:      	mov	x1, x21
   14a64:      	ldr	x9, [x9, #0x640]
   14a68:      	mov	w2, wzr
   14a6c:      	blr	x9
   14a70:      	cbz	w24, 0x14a94 <dial_legacy_open+0xdc>
   14a74:      	ldr	x8, [x19]
   14a78:      	mov	x4, sp
   14a7c:      	mov	x0, x19
   14a80:      	mov	x1, x20
   14a84:      	mov	w2, wzr
   14a88:      	mov	w3, w22
   14a8c:      	ldr	x8, [x8, #0x640]
   14a90:      	blr	x8
   14a94:      	mov	w21, #0x2e9d            // =11933
   14a98:      	mov	x8, xzr
   14a9c:      	add	x9, sp, #0x40
   14aa0:      	movk	w21, #0x10f1, lsl #16
   14aa4:      	mov	x10, sp
   14aa8:      	mov	w11, #0x9e37            // =40503
   14aac:      	ldrb	w12, [x9, x8]
   14ab0:      	ldrb	w13, [x10, x8]
   14ab4:      	add	x8, x8, #0x1
   14ab8:      	cmp	x8, #0x40
   14abc:      	add	w12, w21, w12
   14ac0:      	add	w13, w13, w11
   14ac4:      	add	w12, w12, w13
   14ac8:      	eor	w21, w12, w12, lsr #15
   14acc:      	b.ne	0x14aac <dial_legacy_open+0xf4>
   14ad0:      	mov	w0, #0x15d              // =349
   14ad4:      	bl	0x448c0 <malloc@plt>
   14ad8:      	cbz	x0, 0x14c3c <dial_legacy_open+0x284>
   14adc:      	mov	w8, #0x3644             // =13892
   14ae0:      	mov	w9, #0x100              // =256
   14ae4:      	mov	x20, x0
   14ae8:      	movk	w8, #0x314f, lsl #16
   14aec:      	strh	w9, [x0, #0x4]
   14af0:      	mov	w9, #0x6                // =6
   14af4:      	str	w8, [x0]
   14af8:      	mov	w8, #0xcbc4             // =52164
   14afc:      	movk	w8, #0x16ef, lsl #16
   14b00:      	eor	w8, w8, w8, lsl #13
   14b04:      	eor	w10, w21, w21, lsr #7
   14b08:      	eor	w8, w8, w8, lsr #17
   14b0c:      	eor	w10, w10, w10, lsl #9
   14b10:      	eor	w8, w8, w8, lsl #5
   14b14:      	eor	w21, w10, w10, lsr #13
   14b18:      	add	x10, x9, #0x1
   14b1c:      	cmp	x10, #0x106
   14b20:      	eor	w11, w8, w21, lsr #8
   14b24:      	strb	w11, [x20, x9]
   14b28:      	mov	x9, x10
   14b2c:      	b.ne	0x14b00 <dial_legacy_open+0x148>
   14b30:      	eor	w10, w21, w21, lsr #7
   14b34:      	eor	w8, w8, w8, lsl #13
   14b38:      	eor	w10, w10, w10, lsl #9
   14b3c:      	eor	w8, w8, w8, lsr #17
   14b40:      	eor	w21, w10, w10, lsr #13
   14b44:      	add	x10, x9, #0x1
   14b48:      	eor	w8, w8, w8, lsl #5
   14b4c:      	cmp	x10, #0x112
   14b50:      	lsr	w11, w21, #16
   14b54:      	strb	w11, [x20, x9]
   14b58:      	mov	x9, x10
   14b5c:      	b.ne	0x14b30 <dial_legacy_open+0x178>
   14b60:      	mov	w11, #0x48              // =72
   14b64:      	mov	w10, #0xe8bb            // =59579
   14b68:      	mov	w9, #0x114              // =276
   14b6c:      	movk	w10, #0xba2, lsl #16
   14b70:      	strh	w11, [x20, #0x112]
   14b74:      	mov	w11, #0x16              // =22
   14b78:      	adrp	x12, 0x5000
   14b7c:      	add	x12, x12, #0x4fe
   14b80:      	eor	w8, w8, w8, lsl #13
   14b84:      	eor	w8, w8, w8, lsr #17
   14b88:      	eor	w8, w8, w8, lsl #5
   14b8c:      	lsr	w13, w8, #9
   14b90:      	umull	x14, w13, w10
   14b94:      	lsr	x14, x14, #32
   14b98:      	msub	w13, w14, w11, w13
   14b9c:      	add	x14, x9, #0x1
   14ba0:      	cmp	x14, #0x15c
   14ba4:      	ldrb	w13, [x12, w13, uxtw]
   14ba8:      	strb	w13, [x20, x9]
   14bac:      	mov	x9, x14
   14bb0:      	b.ne	0x14b80 <dial_legacy_open+0x1c8>
   14bb4:      	mov	w0, #0x2b9              // =697
   14bb8:      	strb	wzr, [x20, #0x15c]
   14bbc:      	bl	0x448c0 <malloc@plt>
   14bc0:      	cbz	x0, 0x14c34 <dial_legacy_open+0x27c>
   14bc4:      	mov	x8, xzr
   14bc8:      	add	x9, x0, #0x1
   14bcc:      	adrp	x10, 0x6000
   14bd0:      	add	x10, x10, #0x43e
   14bd4:      	ldrb	w11, [x20, x8]
   14bd8:      	add	x8, x8, #0x1
   14bdc:      	cmp	x8, #0x15c
   14be0:      	lsr	x12, x11, #4
   14be4:      	and	x11, x11, #0xf
   14be8:      	ldrb	w11, [x10, x11]
   14bec:      	ldrb	w12, [x10, x12]
   14bf0:      	sturb	w12, [x9, #-0x1]
   14bf4:      	strb	w11, [x9], #0x2
   14bf8:      	b.ne	0x14bd4 <dial_legacy_open+0x21c>
   14bfc:      	strb	wzr, [x0, #0x2b8]
   14c00:      	mov	x21, x0
   14c04:      	mov	x0, x20
   14c08:      	bl	0x448d0 <free@plt>
   14c0c:      	ldr	x8, [x19]
   14c10:      	mov	x0, x19
   14c14:      	mov	x1, x21
   14c18:      	ldr	x8, [x8, #0x538]
   14c1c:      	blr	x8
   14c20:      	mov	x19, x0
   14c24:      	mov	x0, x21
   14c28:      	bl	0x448d0 <free@plt>
   14c2c:      	mov	x0, x19
   14c30:      	b	0x14c54 <dial_legacy_open+0x29c>
   14c34:      	mov	x0, x20
   14c38:      	bl	0x448d0 <free@plt>
   14c3c:      	ldr	x8, [x19]
   14c40:      	adrp	x1, 0x6000
   14c44:      	add	x1, x1, #0xbe
   14c48:      	mov	x0, x19
   14c4c:      	ldr	x8, [x8, #0x538]
   14c50:      	blr	x8
   14c54:      	ldp	x20, x19, [sp, #0xb0]
   14c58:      	ldp	x22, x21, [sp, #0xa0]
   14c5c:      	ldp	x24, x23, [sp, #0x90]
   14c60:      	ldp	x29, x30, [sp, #0x80]
   14c64:      	add	sp, sp, #0xc0
   14c68:      	ret
   14c6c:      	stp	x29, x30, [sp, #-0x60]!
