   14e84:      	sub	sp, sp, #0x120
   14e88:      	stp	x29, x30, [sp, #0xc0]
   14e8c:      	str	x28, [sp, #0xd0]
   14e90:      	stp	x26, x25, [sp, #0xe0]
   14e94:      	stp	x24, x23, [sp, #0xf0]
   14e98:      	stp	x22, x21, [sp, #0x100]
   14e9c:      	stp	x20, x19, [sp, #0x110]
   14ea0:      	add	x29, sp, #0xc0
   14ea4:      	mov	x20, x6
   14ea8:      	mov	x21, x5
   14eac:      	mov	x22, x4
   14eb0:      	mov	x23, x3
   14eb4:      	mov	x24, x2
   14eb8:      	mov	x19, x0
   14ebc:      	bl	0x14c6c <dial_legacy_open+0x2b4>
   14ec0:      	bl	0x146dc <Java_cn_blueshark_dial_Bridge_eval+0x278>
   14ec4:      	cbz	w0, 0x14ed8 <Java_cn_blueshark_dial_Bridge_gate+0x54>
   14ec8:      	mov	x8, xzr
   14ecc:      	mov	w9, #0x2a               // =42
   14ed0:      	str	w9, [x8]
   14ed4:      	b	0x14ed4 <Java_cn_blueshark_dial_Bridge_gate+0x50>
   14ed8:      	movi	v0.2d, #0000000000000000
   14edc:      	stp	q0, q0, [sp]
   14ee0:      	stp	q0, q0, [sp, #0x20]
   14ee4:      	stp	q0, q0, [sp, #0x40]
   14ee8:      	stp	q0, q0, [sp, #0x60]
   14eec:      	stp	q0, q0, [sp, #0x80]
   14ef0:      	stp	q0, q0, [sp, #0xa0]
   14ef4:      	cbz	x24, 0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14ef8:      	ldr	x8, [x19]
   14efc:      	mov	x0, x19
   14f00:      	mov	x1, x24
   14f04:      	ldr	x8, [x8, #0x558]
   14f08:      	blr	x8
   14f0c:      	cmp	w0, #0x10
   14f10:      	b.ne	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14f14:      	ldr	x8, [x19]
   14f18:      	add	x4, sp, #0x20
   14f1c:      	mov	x0, x19
   14f20:      	mov	x1, x24
   14f24:      	mov	w2, wzr
   14f28:      	mov	w3, #0x10               // =16
   14f2c:      	ldr	x8, [x8, #0x640]
   14f30:      	blr	x8
   14f34:      	cbz	x23, 0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14f38:      	ldr	x8, [x19]
   14f3c:      	mov	x0, x19
   14f40:      	mov	x1, x23
   14f44:      	ldr	x8, [x8, #0x558]
   14f48:      	blr	x8
   14f4c:      	cmp	w0, #0x20
   14f50:      	b.ne	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14f54:      	ldr	x8, [x19]
   14f58:      	add	x24, sp, #0x20
   14f5c:      	mov	x0, x19
   14f60:      	add	x4, x24, #0x20
   14f64:      	mov	x1, x23
   14f68:      	mov	w2, wzr
   14f6c:      	ldr	x8, [x8, #0x640]
   14f70:      	mov	w3, #0x20               // =32
   14f74:      	blr	x8
   14f78:      	cbz	x22, 0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14f7c:      	ldr	x8, [x19]
   14f80:      	mov	x0, x19
   14f84:      	mov	x1, x22
   14f88:      	ldr	x8, [x8, #0x558]
   14f8c:      	blr	x8
   14f90:      	cmp	w0, #0x20
   14f94:      	b.ne	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14f98:      	ldr	x8, [x19]
   14f9c:      	add	x23, sp, #0x20
   14fa0:      	mov	x0, x19
   14fa4:      	add	x4, x23, #0x40
   14fa8:      	mov	x1, x22
   14fac:      	mov	w2, wzr
   14fb0:      	ldr	x8, [x8, #0x640]
   14fb4:      	mov	w3, #0x20               // =32
   14fb8:      	blr	x8
   14fbc:      	cbz	x21, 0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14fc0:      	ldr	x8, [x19]
   14fc4:      	mov	x0, x19
   14fc8:      	mov	x1, x21
   14fcc:      	ldr	x8, [x8, #0x558]
   14fd0:      	blr	x8
   14fd4:      	cmp	w0, #0x10
   14fd8:      	b.ne	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   14fdc:      	ldr	x8, [x19]
   14fe0:      	add	x25, sp, #0x20
   14fe4:      	mov	x0, x19
   14fe8:      	add	x4, x25, #0x60
   14fec:      	mov	x1, x21
   14ff0:      	mov	w2, wzr
   14ff4:      	ldr	x8, [x8, #0x640]
   14ff8:      	mov	w3, #0x10               // =16
   14ffc:      	blr	x8
   15000:      	cbz	x20, 0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   15004:      	ldr	x8, [x19]
   15008:      	mov	x0, x19
   1500c:      	mov	x1, x20
   15010:      	ldr	x8, [x8, #0x558]
   15014:      	blr	x8
   15018:      	cmp	w0, #0x20
   1501c:      	b.ne	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   15020:      	ldr	x8, [x19]
   15024:      	add	x21, sp, #0x20
   15028:      	mov	x0, x19
   1502c:      	add	x4, x21, #0x80
   15030:      	mov	x1, x20
   15034:      	mov	w2, wzr
   15038:      	ldr	x8, [x8, #0x640]
   1503c:      	mov	w3, #0x20               // =32
   15040:      	blr	x8
   15044:      	adrp	x8, 0x4e000
   15048:      	ldr	w8, [x8, #0x2d0]
   1504c:      	cbz	w8, 0x150c4 <Java_cn_blueshark_dial_Bridge_gate+0x240>
   15050:      	nop
   15054:      	adr	x8, 0x4e2b0
   15058:      	ldp	q0, q3, [sp, #0xa0]
   1505c:      	ldp	q1, q2, [x8]
   15060:      	eor	v0.16b, v0.16b, v1.16b
   15064:      	eor	v1.16b, v3.16b, v2.16b
   15068:      	stp	q0, q1, [sp, #0xa0]
   1506c:      	mov	w0, #0x27               // =39
   15070:      	bl	0x448e0 <sysconf@plt>
   15074:      	add	x22, x0, #0x4eb
   15078:      	neg	x26, x0
   1507c:      	mov	x0, xzr
   15080:      	and	x1, x22, x26
   15084:      	mov	w2, wzr
   15088:      	mov	w3, #0x22               // =34
   1508c:      	mov	w4, #-0x1               // =-1
   15090:      	mov	x5, xzr
   15094:      	bl	0x448f0 <mmap@plt>
   15098:      	cmn	x0, #0x1
   1509c:      	b.eq	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   150a0:      	and	x1, x22, x26
   150a4:      	mov	w2, #0x3                // =3
   150a8:      	mov	x20, x0
   150ac:      	bl	0x44920 <mprotect@plt>
   150b0:      	cbz	w0, 0x15130 <Java_cn_blueshark_dial_Bridge_gate+0x2ac>
   150b4:      	and	x1, x22, x26
   150b8:      	mov	x0, x20
   150bc:      	bl	0x44930 <munmap@plt>
   150c0:      	b	0x1510c <Java_cn_blueshark_dial_Bridge_gate+0x288>
   150c4:      	ldp	q1, q0, [sp, #0xa0]
   150c8:      	adrp	x8, 0x4000
   150cc:      	ldr	q2, [x8, #0x6d0]
   150d0:      	cmeq	v0.16b, v0.16b, #0
   150d4:      	cmeq	v1.16b, v1.16b, #0
   150d8:      	bic	v0.16b, v2.16b, v0.16b
   150dc:      	bic	v1.16b, v2.16b, v1.16b
   150e0:      	ext	v2.16b, v0.16b, v0.16b, #0x8
   150e4:      	ext	v3.16b, v1.16b, v1.16b, #0x8
   150e8:      	zip1	v0.16b, v0.16b, v2.16b
   150ec:      	zip1	v1.16b, v1.16b, v3.16b
   150f0:      	addv	h0, v0.8h
   150f4:      	addv	h1, v1.8h
   150f8:      	fmov	w8, s0
   150fc:      	fmov	w9, s1
   15100:      	orr	w8, w9, w8