
sc.elf:	file format elf64-littleaarch64

Disassembly of section PT_LOAD#0:

0000000000011000 <PT_LOAD#0>:
   11000:      	sub	sp, sp, #0xb0
   11004:      	mov	w8, #0x8781             // =34689
   11008:      	stp	x29, x30, [sp, #0x50]
   1100c:      	add	x29, sp, #0x50
   11010:      	movk	w8, #0x9259, lsl #16
   11014:      	stp	x28, x27, [sp, #0x60]
   11018:      	stp	x26, x25, [sp, #0x70]
   1101c:      	sub	x25, x29, #0x20
   11020:      	stp	x24, x23, [sp, #0x80]
   11024:      	mov	w23, #0x8               // =8
   11028:      	mov	w24, #0x4               // =4
   1102c:      	stp	x22, x21, [sp, #0x90]
   11030:      	mov	w21, wzr
   11034:      	add	x22, sp, #0x8
   11038:      	stp	x20, x19, [sp, #0xa0]
   1103c:      	mov	x19, x0
   11040:      	mov	x20, xzr
   11044:      	stur	w8, [x29, #-0x20]
   11048:      	mov	w8, #0xb4a7             // =46247
   1104c:      	movk	w8, #0x82ae, lsl #16
   11050:      	stur	w8, [x29, #-0x1c]
   11054:      	mov	w8, #0x9395             // =37781
   11058:      	movk	w8, #0x14c9, lsl #16
   1105c:      	stur	w8, [x29, #-0x18]
   11060:      	mov	w8, #0xc1e2             // =49634
   11064:      	movk	w8, #0x37c6, lsl #16
   11068:      	stur	w8, [x29, #-0x14]
   1106c:      	mov	w8, #0x3693             // =13971
   11070:      	movk	w8, #0xbc7b, lsl #16
   11074:      	stur	w8, [x29, #-0x10]
   11078:      	mov	w8, #0x297              // =663
   1107c:      	movk	w8, #0x902f, lsl #16
   11080:      	stur	w8, [x29, #-0xc]
   11084:      	mov	w8, #0x79bd             // =31165
   11088:      	movk	w8, #0xbeb4, lsl #16
   1108c:      	stur	w8, [x29, #-0x8]
   11090:      	mov	w8, #0xe035             // =57397
   11094:      	movk	w8, #0xe784, lsl #16
   11098:      	stur	w8, [x29, #-0x4]
   1109c:      	stp	x1, x2, [sp, #0x8]
   110a0:      	stp	x3, x4, [sp, #0x18]
   110a4:      	str	x5, [sp, #0x28]
   110a8:      	b	0x110b8 <PT_LOAD#0+0xb8>
   110ac:      	add	x20, x20, #0x1
   110b0:      	cmp	x20, #0x5
   110b4:      	b.eq	0x11118 <PT_LOAD#0+0x118>
   110b8:      	cmp	x20, #0x3
   110bc:      	ldr	x8, [x22, x20, lsl #3]
   110c0:      	mov	w26, w21
   110c4:      	ccmp	x20, #0x0, #0x4, ne
   110c8:      	csel	w27, w24, w23, eq
   110cc:      	add	x28, x8, #0x3
   110d0:      	add	w21, w27, w21
   110d4:      	b	0x110e4 <PT_LOAD#0+0xe4>
   110d8:      	subs	w27, w27, #0x1
   110dc:      	add	x28, x28, #0x4
   110e0:      	b.eq	0x110ac <PT_LOAD#0+0xac>
   110e4:      	and	w8, w26, #0x7
   110e8:      	ldur	w9, [x28, #-0x3]
   110ec:      	add	w26, w26, #0x1
   110f0:      	ubfiz	x8, x8, #2, #32
   110f4:      	tst	w26, #0x7
   110f8:      	ldr	w10, [x25, x8]
   110fc:      	eor	w9, w9, w10
   11100:      	str	w9, [x25, x8]
   11104:      	b.ne	0x110d8 <PT_LOAD#0+0xd8>
   11108:      	sub	x0, x29, #0x20
   1110c:      	mov	w1, #0x2                // =2
   11110:      	bl	0x11174 <PT_LOAD#0+0x174>
   11114:      	b	0x110d8 <PT_LOAD#0+0xd8>
   11118:      	sub	x0, x29, #0x20
   1111c:      	mov	w1, #0xa                // =10
   11120:      	sub	x20, x29, #0x20
   11124:      	bl	0x11174 <PT_LOAD#0+0x174>
   11128:      	mov	w8, wzr
   1112c:      	mov	x9, xzr
   11130:      	and	x10, x9, #0xfffffffc
   11134:      	and	w11, w8, #0x18
   11138:      	add	w8, w8, #0x8
   1113c:      	ldr	w10, [x20, x10]
   11140:      	lsr	w10, w10, w11
   11144:      	strb	w10, [x19, x9]
   11148:      	add	x9, x9, #0x1
   1114c:      	cmp	x9, #0x20
   11150:      	b.ne	0x11130 <PT_LOAD#0+0x130>
   11154:      	ldp	x20, x19, [sp, #0xa0]
   11158:      	ldp	x22, x21, [sp, #0x90]
   1115c:      	ldp	x24, x23, [sp, #0x80]
   11160:      	ldp	x26, x25, [sp, #0x70]
   11164:      	ldp	x28, x27, [sp, #0x60]
   11168:      	ldp	x29, x30, [sp, #0x50]
   1116c:      	add	sp, sp, #0xb0
   11170:      	ret
   11174:      	cbz	w1, 0x114e8 <PT_LOAD#0+0x4e8>
   11178:      	mov	w8, #0xca6b             // =51819
   1117c:      	movk	w8, #0x85eb, lsl #16
   11180:      	ldr	w9, [x0, #0x4]
   11184:      	ldr	w10, [x0]
   11188:      	subs	w1, w1, #0x1
   1118c:      	add	w9, w10, w9
   11190:      	str	w9, [x0]
   11194:      	ldr	w9, [x0]
   11198:      	ldr	w10, [x0, #0xc]
   1119c:      	eor	w9, w10, w9
   111a0:      	str	w9, [x0, #0xc]
   111a4:      	ldr	w9, [x0, #0xc]
   111a8:      	ror	w9, w9, #0x10
   111ac:      	str	w9, [x0, #0xc]
   111b0:      	ldr	w9, [x0, #0xc]
   111b4:      	ldr	w10, [x0, #0x8]
   111b8:      	add	w9, w10, w9
   111bc:      	str	w9, [x0, #0x8]
   111c0:      	ldr	w9, [x0, #0x8]
   111c4:      	ldr	w10, [x0, #0x4]
   111c8:      	eor	w9, w10, w9
   111cc:      	str	w9, [x0, #0x4]
   111d0:      	ldr	w9, [x0, #0x4]
   111d4:      	ror	w9, w9, #0x14
   111d8:      	str	w9, [x0, #0x4]
   111dc:      	ldr	w9, [x0, #0x4]
   111e0:      	ldr	w10, [x0]
   111e4:      	add	w9, w10, w9
   111e8:      	str	w9, [x0]
   111ec:      	ldr	w9, [x0]
   111f0:      	ldr	w10, [x0, #0xc]
   111f4:      	eor	w9, w10, w9
   111f8:      	str	w9, [x0, #0xc]
   111fc:      	ldr	w9, [x0, #0xc]
   11200:      	ror	w9, w9, #0x18
   11204:      	str	w9, [x0, #0xc]
   11208:      	ldr	w9, [x0, #0xc]
   1120c:      	ldr	w10, [x0, #0x8]
   11210:      	add	w9, w10, w9
   11214:      	str	w9, [x0, #0x8]
   11218:      	ldr	w9, [x0, #0x8]
   1121c:      	ldr	w10, [x0, #0x4]
   11220:      	eor	w9, w10, w9
   11224:      	str	w9, [x0, #0x4]
   11228:      	ldr	w9, [x0, #0x4]
   1122c:      	ror	w9, w9, #0x19
   11230:      	str	w9, [x0, #0x4]
   11234:      	ldr	w9, [x0, #0x14]
   11238:      	ldr	w10, [x0, #0x10]
   1123c:      	add	w9, w10, w9
   11240:      	str	w9, [x0, #0x10]
   11244:      	ldr	w9, [x0, #0x10]
   11248:      	ldr	w10, [x0, #0x1c]
   1124c:      	eor	w9, w10, w9
   11250:      	str	w9, [x0, #0x1c]
   11254:      	ldr	w9, [x0, #0x1c]
   11258:      	ror	w9, w9, #0x10
   1125c:      	str	w9, [x0, #0x1c]
   11260:      	ldr	w9, [x0, #0x1c]
   11264:      	ldr	w10, [x0, #0x18]
   11268:      	add	w9, w10, w9
   1126c:      	str	w9, [x0, #0x18]
   11270:      	ldr	w9, [x0, #0x18]
   11274:      	ldr	w10, [x0, #0x14]
   11278:      	eor	w9, w10, w9
   1127c:      	str	w9, [x0, #0x14]
   11280:      	ldr	w9, [x0, #0x14]
   11284:      	ror	w9, w9, #0x14
   11288:      	str	w9, [x0, #0x14]
   1128c:      	ldr	w9, [x0, #0x14]
   11290:      	ldr	w10, [x0, #0x10]
   11294:      	add	w9, w10, w9
   11298:      	str	w9, [x0, #0x10]
   1129c:      	ldr	w9, [x0, #0x10]
   112a0:      	ldr	w10, [x0, #0x1c]
   112a4:      	eor	w9, w10, w9
   112a8:      	str	w9, [x0, #0x1c]
   112ac:      	ldr	w9, [x0, #0x1c]
   112b0:      	ror	w9, w9, #0x18
   112b4:      	str	w9, [x0, #0x1c]
   112b8:      	ldr	w9, [x0, #0x1c]
   112bc:      	ldr	w10, [x0, #0x18]
   112c0:      	add	w9, w10, w9
   112c4:      	str	w9, [x0, #0x18]
   112c8:      	ldr	w9, [x0, #0x18]
   112cc:      	ldr	w10, [x0, #0x14]
   112d0:      	eor	w9, w10, w9
   112d4:      	str	w9, [x0, #0x14]
   112d8:      	ldr	w9, [x0, #0x14]
   112dc:      	ror	w9, w9, #0x19
   112e0:      	str	w9, [x0, #0x14]
   112e4:      	ldr	w9, [x0, #0x14]
   112e8:      	ldr	w10, [x0]
   112ec:      	add	w9, w10, w9
   112f0:      	str	w9, [x0]
   112f4:      	ldr	w9, [x0]
   112f8:      	ldr	w10, [x0, #0x1c]
   112fc:      	eor	w9, w10, w9
   11300:      	str	w9, [x0, #0x1c]
   11304:      	ldr	w9, [x0, #0x1c]
   11308:      	ror	w9, w9, #0x10
   1130c:      	str	w9, [x0, #0x1c]
   11310:      	ldr	w9, [x0, #0x1c]
   11314:      	ldr	w10, [x0, #0x8]
   11318:      	add	w9, w10, w9
   1131c:      	str	w9, [x0, #0x8]
   11320:      	ldr	w9, [x0, #0x8]
   11324:      	ldr	w10, [x0, #0x14]
   11328:      	eor	w9, w10, w9
   1132c:      	str	w9, [x0, #0x14]
   11330:      	ldr	w9, [x0, #0x14]
   11334:      	ror	w9, w9, #0x14
   11338:      	str	w9, [x0, #0x14]
   1133c:      	ldr	w9, [x0, #0x14]
   11340:      	ldr	w10, [x0]
   11344:      	add	w9, w10, w9
   11348:      	str	w9, [x0]
   1134c:      	ldr	w9, [x0]
   11350:      	ldr	w10, [x0, #0x1c]
   11354:      	eor	w9, w10, w9
   11358:      	str	w9, [x0, #0x1c]
   1135c:      	ldr	w9, [x0, #0x1c]
   11360:      	ror	w9, w9, #0x18
   11364:      	str	w9, [x0, #0x1c]
   11368:      	ldr	w9, [x0, #0x1c]
   1136c:      	ldr	w10, [x0, #0x8]
   11370:      	add	w9, w10, w9
   11374:      	str	w9, [x0, #0x8]
   11378:      	ldr	w9, [x0, #0x8]
   1137c:      	ldr	w10, [x0, #0x14]
   11380:      	eor	w9, w10, w9
   11384:      	str	w9, [x0, #0x14]
   11388:      	ldr	w9, [x0, #0x14]
   1138c:      	ror	w9, w9, #0x19
   11390:      	str	w9, [x0, #0x14]
   11394:      	ldr	w9, [x0, #0x4]
   11398:      	ldr	w10, [x0, #0x10]
   1139c:      	add	w9, w10, w9
   113a0:      	str	w9, [x0, #0x10]
   113a4:      	ldr	w9, [x0, #0x10]
   113a8:      	ldr	w10, [x0, #0xc]
   113ac:      	eor	w9, w10, w9
   113b0:      	str	w9, [x0, #0xc]
   113b4:      	ldr	w9, [x0, #0xc]
   113b8:      	ror	w9, w9, #0x10
   113bc:      	str	w9, [x0, #0xc]
   113c0:      	ldr	w9, [x0, #0xc]
   113c4:      	ldr	w10, [x0, #0x18]
   113c8:      	add	w9, w10, w9
   113cc:      	str	w9, [x0, #0x18]
   113d0:      	ldr	w9, [x0, #0x18]
   113d4:      	ldr	w10, [x0, #0x4]
   113d8:      	eor	w9, w10, w9
   113dc:      	str	w9, [x0, #0x4]
   113e0:      	ldr	w9, [x0, #0x4]
   113e4:      	ror	w9, w9, #0x14
   113e8:      	str	w9, [x0, #0x4]
   113ec:      	ldr	w9, [x0, #0x4]
   113f0:      	ldr	w10, [x0, #0x10]
   113f4:      	add	w9, w10, w9
   113f8:      	str	w9, [x0, #0x10]
   113fc:      	ldr	w9, [x0, #0x10]
   11400:      	ldr	w10, [x0, #0xc]
   11404:      	eor	w9, w10, w9
   11408:      	str	w9, [x0, #0xc]
   1140c:      	ldr	w9, [x0, #0xc]
   11410:      	ror	w9, w9, #0x18
   11414:      	str	w9, [x0, #0xc]
   11418:      	ldr	w9, [x0, #0xc]
   1141c:      	ldr	w10, [x0, #0x18]
   11420:      	add	w9, w10, w9
   11424:      	str	w9, [x0, #0x18]
   11428:      	ldr	w9, [x0, #0x18]
   1142c:      	ldr	w10, [x0, #0x4]
   11430:      	eor	w9, w10, w9
   11434:      	str	w9, [x0, #0x4]
   11438:      	ldr	w9, [x0, #0x4]
   1143c:      	ror	w9, w9, #0x19
   11440:      	str	w9, [x0, #0x4]
   11444:      	ldr	w9, [x0]
   11448:      	ldr	w10, [x0]
   1144c:      	mul	w9, w9, w8
   11450:      	eor	w9, w9, w10, lsr #13
   11454:      	str	w9, [x0]
   11458:      	ldr	w9, [x0, #0x4]
   1145c:      	ldr	w10, [x0, #0x4]
   11460:      	mul	w9, w9, w8
   11464:      	eor	w9, w9, w10, lsr #13
   11468:      	str	w9, [x0, #0x4]
   1146c:      	ldr	w9, [x0, #0x8]
   11470:      	ldr	w10, [x0, #0x8]
   11474:      	mul	w9, w9, w8
   11478:      	eor	w9, w9, w10, lsr #13
   1147c:      	str	w9, [x0, #0x8]
   11480:      	ldr	w9, [x0, #0xc]
   11484:      	ldr	w10, [x0, #0xc]
   11488:      	mul	w9, w9, w8
   1148c:      	eor	w9, w9, w10, lsr #13
   11490:      	str	w9, [x0, #0xc]
   11494:      	ldr	w9, [x0, #0x10]
   11498:      	ldr	w10, [x0, #0x10]
   1149c:      	mul	w9, w9, w8
   114a0:      	eor	w9, w9, w10, lsr #13
   114a4:      	str	w9, [x0, #0x10]
   114a8:      	ldr	w9, [x0, #0x14]
   114ac:      	ldr	w10, [x0, #0x14]
   114b0:      	mul	w9, w9, w8
   114b4:      	eor	w9, w9, w10, lsr #13
   114b8:      	str	w9, [x0, #0x14]
   114bc:      	ldr	w9, [x0, #0x18]
   114c0:      	ldr	w10, [x0, #0x18]
   114c4:      	mul	w9, w9, w8
   114c8:      	eor	w9, w9, w10, lsr #13
   114cc:      	str	w9, [x0, #0x18]
   114d0:      	ldr	w9, [x0, #0x1c]
   114d4:      	ldr	w10, [x0, #0x1c]
   114d8:      	mul	w9, w9, w8
   114dc:      	eor	w9, w9, w10, lsr #13
   114e0:      	str	w9, [x0, #0x1c]
   114e4:      	b.ne	0x11180 <PT_LOAD#0+0x180>
   114e8:      	ret
