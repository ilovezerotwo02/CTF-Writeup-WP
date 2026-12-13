
.tmp/shellcode.elf:	file format elf64-littleaarch64

Disassembly of section .text:

0000000000000000 <.text>:
       0:      	sub	sp, sp, #0xb0
       4:      	mov	w8, #0x8781             // =34689
       8:      	stp	x29, x30, [sp, #0x50]
       c:      	add	x29, sp, #0x50
      10:      	movk	w8, #0x9259, lsl #16
      14:      	stp	x28, x27, [sp, #0x60]
      18:      	stp	x26, x25, [sp, #0x70]
      1c:      	sub	x25, x29, #0x20
      20:      	stp	x24, x23, [sp, #0x80]
      24:      	mov	w23, #0x8               // =8
      28:      	mov	w24, #0x4               // =4
      2c:      	stp	x22, x21, [sp, #0x90]
      30:      	mov	w21, wzr
      34:      	add	x22, sp, #0x8
      38:      	stp	x20, x19, [sp, #0xa0]
      3c:      	mov	x19, x0
      40:      	mov	x20, xzr
      44:      	stur	w8, [x29, #-0x20]
      48:      	mov	w8, #0xb4a7             // =46247
      4c:      	movk	w8, #0x82ae, lsl #16
      50:      	stur	w8, [x29, #-0x1c]
      54:      	mov	w8, #0x9395             // =37781
      58:      	movk	w8, #0x14c9, lsl #16
      5c:      	stur	w8, [x29, #-0x18]
      60:      	mov	w8, #0xc1e2             // =49634
      64:      	movk	w8, #0x37c6, lsl #16
      68:      	stur	w8, [x29, #-0x14]
      6c:      	mov	w8, #0x3693             // =13971
      70:      	movk	w8, #0xbc7b, lsl #16
      74:      	stur	w8, [x29, #-0x10]
      78:      	mov	w8, #0x297              // =663
      7c:      	movk	w8, #0x902f, lsl #16
      80:      	stur	w8, [x29, #-0xc]
      84:      	mov	w8, #0x79bd             // =31165
      88:      	movk	w8, #0xbeb4, lsl #16
      8c:      	stur	w8, [x29, #-0x8]
      90:      	mov	w8, #0xe035             // =57397
      94:      	movk	w8, #0xe784, lsl #16
      98:      	stur	w8, [x29, #-0x4]
      9c:      	stp	x1, x2, [sp, #0x8]
      a0:      	stp	x3, x4, [sp, #0x18]
      a4:      	str	x5, [sp, #0x28]
      a8:      	b	0xb8 <.text+0xb8>
      ac:      	add	x20, x20, #0x1
      b0:      	cmp	x20, #0x5
      b4:      	b.eq	0x118 <.text+0x118>
      b8:      	cmp	x20, #0x3
      bc:      	ldr	x8, [x22, x20, lsl #3]
      c0:      	mov	w26, w21
      c4:      	ccmp	x20, #0x0, #0x4, ne
      c8:      	csel	w27, w24, w23, eq
      cc:      	add	x28, x8, #0x3
      d0:      	add	w21, w27, w21
      d4:      	b	0xe4 <.text+0xe4>
      d8:      	subs	w27, w27, #0x1
      dc:      	add	x28, x28, #0x4
      e0:      	b.eq	0xac <.text+0xac>
      e4:      	and	w8, w26, #0x7
      e8:      	ldur	w9, [x28, #-0x3]
      ec:      	add	w26, w26, #0x1
      f0:      	ubfiz	x8, x8, #2, #32
      f4:      	tst	w26, #0x7
      f8:      	ldr	w10, [x25, x8]
      fc:      	eor	w9, w9, w10
     100:      	str	w9, [x25, x8]
     104:      	b.ne	0xd8 <.text+0xd8>
     108:      	sub	x0, x29, #0x20
     10c:      	mov	w1, #0x2                // =2
     110:      	bl	0x174 <.text+0x174>
     114:      	b	0xd8 <.text+0xd8>
     118:      	sub	x0, x29, #0x20
     11c:      	mov	w1, #0xa                // =10
     120:      	sub	x20, x29, #0x20
     124:      	bl	0x174 <.text+0x174>
     128:      	mov	w8, wzr
     12c:      	mov	x9, xzr
     130:      	and	x10, x9, #0xfffffffc
     134:      	and	w11, w8, #0x18
     138:      	add	w8, w8, #0x8
     13c:      	ldr	w10, [x20, x10]
     140:      	lsr	w10, w10, w11
     144:      	strb	w10, [x19, x9]
     148:      	add	x9, x9, #0x1
     14c:      	cmp	x9, #0x20
     150:      	b.ne	0x130 <.text+0x130>
     154:      	ldp	x20, x19, [sp, #0xa0]
     158:      	ldp	x22, x21, [sp, #0x90]
     15c:      	ldp	x24, x23, [sp, #0x80]
     160:      	ldp	x26, x25, [sp, #0x70]
     164:      	ldp	x28, x27, [sp, #0x60]
     168:      	ldp	x29, x30, [sp, #0x50]
     16c:      	add	sp, sp, #0xb0
     170:      	ret
     174:      	cbz	w1, 0x4e8 <.text+0x4e8>
     178:      	mov	w8, #0xca6b             // =51819
     17c:      	movk	w8, #0x85eb, lsl #16
     180:      	ldr	w9, [x0, #0x4]
     184:      	ldr	w10, [x0]
     188:      	subs	w1, w1, #0x1
     18c:      	add	w9, w10, w9
     190:      	str	w9, [x0]
     194:      	ldr	w9, [x0]
     198:      	ldr	w10, [x0, #0xc]
     19c:      	eor	w9, w10, w9
     1a0:      	str	w9, [x0, #0xc]
     1a4:      	ldr	w9, [x0, #0xc]
     1a8:      	ror	w9, w9, #0x10
     1ac:      	str	w9, [x0, #0xc]
     1b0:      	ldr	w9, [x0, #0xc]
     1b4:      	ldr	w10, [x0, #0x8]
     1b8:      	add	w9, w10, w9
     1bc:      	str	w9, [x0, #0x8]
     1c0:      	ldr	w9, [x0, #0x8]
     1c4:      	ldr	w10, [x0, #0x4]
     1c8:      	eor	w9, w10, w9
     1cc:      	str	w9, [x0, #0x4]
     1d0:      	ldr	w9, [x0, #0x4]
     1d4:      	ror	w9, w9, #0x14
     1d8:      	str	w9, [x0, #0x4]
     1dc:      	ldr	w9, [x0, #0x4]
     1e0:      	ldr	w10, [x0]
     1e4:      	add	w9, w10, w9
     1e8:      	str	w9, [x0]
     1ec:      	ldr	w9, [x0]
     1f0:      	ldr	w10, [x0, #0xc]
     1f4:      	eor	w9, w10, w9
     1f8:      	str	w9, [x0, #0xc]
     1fc:      	ldr	w9, [x0, #0xc]
     200:      	ror	w9, w9, #0x18
     204:      	str	w9, [x0, #0xc]
     208:      	ldr	w9, [x0, #0xc]
     20c:      	ldr	w10, [x0, #0x8]
     210:      	add	w9, w10, w9
     214:      	str	w9, [x0, #0x8]
     218:      	ldr	w9, [x0, #0x8]
     21c:      	ldr	w10, [x0, #0x4]
     220:      	eor	w9, w10, w9
     224:      	str	w9, [x0, #0x4]
     228:      	ldr	w9, [x0, #0x4]
     22c:      	ror	w9, w9, #0x19
     230:      	str	w9, [x0, #0x4]
     234:      	ldr	w9, [x0, #0x14]
     238:      	ldr	w10, [x0, #0x10]
     23c:      	add	w9, w10, w9
     240:      	str	w9, [x0, #0x10]
     244:      	ldr	w9, [x0, #0x10]
     248:      	ldr	w10, [x0, #0x1c]
     24c:      	eor	w9, w10, w9
     250:      	str	w9, [x0, #0x1c]
     254:      	ldr	w9, [x0, #0x1c]
     258:      	ror	w9, w9, #0x10
     25c:      	str	w9, [x0, #0x1c]
     260:      	ldr	w9, [x0, #0x1c]
     264:      	ldr	w10, [x0, #0x18]
     268:      	add	w9, w10, w9
     26c:      	str	w9, [x0, #0x18]
     270:      	ldr	w9, [x0, #0x18]
     274:      	ldr	w10, [x0, #0x14]
     278:      	eor	w9, w10, w9
     27c:      	str	w9, [x0, #0x14]
     280:      	ldr	w9, [x0, #0x14]
     284:      	ror	w9, w9, #0x14
     288:      	str	w9, [x0, #0x14]
     28c:      	ldr	w9, [x0, #0x14]
     290:      	ldr	w10, [x0, #0x10]
     294:      	add	w9, w10, w9
     298:      	str	w9, [x0, #0x10]
     29c:      	ldr	w9, [x0, #0x10]
     2a0:      	ldr	w10, [x0, #0x1c]
     2a4:      	eor	w9, w10, w9
     2a8:      	str	w9, [x0, #0x1c]
     2ac:      	ldr	w9, [x0, #0x1c]
     2b0:      	ror	w9, w9, #0x18
     2b4:      	str	w9, [x0, #0x1c]
     2b8:      	ldr	w9, [x0, #0x1c]
     2bc:      	ldr	w10, [x0, #0x18]
     2c0:      	add	w9, w10, w9
     2c4:      	str	w9, [x0, #0x18]
     2c8:      	ldr	w9, [x0, #0x18]
     2cc:      	ldr	w10, [x0, #0x14]
     2d0:      	eor	w9, w10, w9
     2d4:      	str	w9, [x0, #0x14]
     2d8:      	ldr	w9, [x0, #0x14]
     2dc:      	ror	w9, w9, #0x19
     2e0:      	str	w9, [x0, #0x14]
     2e4:      	ldr	w9, [x0, #0x14]
     2e8:      	ldr	w10, [x0]
     2ec:      	add	w9, w10, w9
     2f0:      	str	w9, [x0]
     2f4:      	ldr	w9, [x0]
     2f8:      	ldr	w10, [x0, #0x1c]
     2fc:      	eor	w9, w10, w9
     300:      	str	w9, [x0, #0x1c]
     304:      	ldr	w9, [x0, #0x1c]
     308:      	ror	w9, w9, #0x10
     30c:      	str	w9, [x0, #0x1c]
     310:      	ldr	w9, [x0, #0x1c]
     314:      	ldr	w10, [x0, #0x8]
     318:      	add	w9, w10, w9
     31c:      	str	w9, [x0, #0x8]
     320:      	ldr	w9, [x0, #0x8]
     324:      	ldr	w10, [x0, #0x14]
     328:      	eor	w9, w10, w9
     32c:      	str	w9, [x0, #0x14]
     330:      	ldr	w9, [x0, #0x14]
     334:      	ror	w9, w9, #0x14
     338:      	str	w9, [x0, #0x14]
     33c:      	ldr	w9, [x0, #0x14]
     340:      	ldr	w10, [x0]
     344:      	add	w9, w10, w9
     348:      	str	w9, [x0]
     34c:      	ldr	w9, [x0]
     350:      	ldr	w10, [x0, #0x1c]
     354:      	eor	w9, w10, w9
     358:      	str	w9, [x0, #0x1c]
     35c:      	ldr	w9, [x0, #0x1c]
     360:      	ror	w9, w9, #0x18
     364:      	str	w9, [x0, #0x1c]
     368:      	ldr	w9, [x0, #0x1c]
     36c:      	ldr	w10, [x0, #0x8]
     370:      	add	w9, w10, w9
     374:      	str	w9, [x0, #0x8]
     378:      	ldr	w9, [x0, #0x8]
     37c:      	ldr	w10, [x0, #0x14]
     380:      	eor	w9, w10, w9
     384:      	str	w9, [x0, #0x14]
     388:      	ldr	w9, [x0, #0x14]
     38c:      	ror	w9, w9, #0x19
     390:      	str	w9, [x0, #0x14]
     394:      	ldr	w9, [x0, #0x4]
     398:      	ldr	w10, [x0, #0x10]
     39c:      	add	w9, w10, w9
     3a0:      	str	w9, [x0, #0x10]
     3a4:      	ldr	w9, [x0, #0x10]
     3a8:      	ldr	w10, [x0, #0xc]
     3ac:      	eor	w9, w10, w9
     3b0:      	str	w9, [x0, #0xc]
     3b4:      	ldr	w9, [x0, #0xc]
     3b8:      	ror	w9, w9, #0x10
     3bc:      	str	w9, [x0, #0xc]
     3c0:      	ldr	w9, [x0, #0xc]
     3c4:      	ldr	w10, [x0, #0x18]
     3c8:      	add	w9, w10, w9
     3cc:      	str	w9, [x0, #0x18]
     3d0:      	ldr	w9, [x0, #0x18]
     3d4:      	ldr	w10, [x0, #0x4]
     3d8:      	eor	w9, w10, w9
     3dc:      	str	w9, [x0, #0x4]
     3e0:      	ldr	w9, [x0, #0x4]
     3e4:      	ror	w9, w9, #0x14
     3e8:      	str	w9, [x0, #0x4]
     3ec:      	ldr	w9, [x0, #0x4]
     3f0:      	ldr	w10, [x0, #0x10]
     3f4:      	add	w9, w10, w9
     3f8:      	str	w9, [x0, #0x10]
     3fc:      	ldr	w9, [x0, #0x10]
     400:      	ldr	w10, [x0, #0xc]
     404:      	eor	w9, w10, w9
     408:      	str	w9, [x0, #0xc]
     40c:      	ldr	w9, [x0, #0xc]
     410:      	ror	w9, w9, #0x18
     414:      	str	w9, [x0, #0xc]
     418:      	ldr	w9, [x0, #0xc]
     41c:      	ldr	w10, [x0, #0x18]
     420:      	add	w9, w10, w9
     424:      	str	w9, [x0, #0x18]
     428:      	ldr	w9, [x0, #0x18]
     42c:      	ldr	w10, [x0, #0x4]
     430:      	eor	w9, w10, w9
     434:      	str	w9, [x0, #0x4]
     438:      	ldr	w9, [x0, #0x4]
     43c:      	ror	w9, w9, #0x19
     440:      	str	w9, [x0, #0x4]
     444:      	ldr	w9, [x0]
     448:      	ldr	w10, [x0]
     44c:      	mul	w9, w9, w8
     450:      	eor	w9, w9, w10, lsr #13
     454:      	str	w9, [x0]
     458:      	ldr	w9, [x0, #0x4]
     45c:      	ldr	w10, [x0, #0x4]
     460:      	mul	w9, w9, w8
     464:      	eor	w9, w9, w10, lsr #13
     468:      	str	w9, [x0, #0x4]
     46c:      	ldr	w9, [x0, #0x8]
     470:      	ldr	w10, [x0, #0x8]
     474:      	mul	w9, w9, w8
     478:      	eor	w9, w9, w10, lsr #13
     47c:      	str	w9, [x0, #0x8]
     480:      	ldr	w9, [x0, #0xc]
     484:      	ldr	w10, [x0, #0xc]
     488:      	mul	w9, w9, w8
     48c:      	eor	w9, w9, w10, lsr #13
     490:      	str	w9, [x0, #0xc]
     494:      	ldr	w9, [x0, #0x10]
     498:      	ldr	w10, [x0, #0x10]
     49c:      	mul	w9, w9, w8
     4a0:      	eor	w9, w9, w10, lsr #13
     4a4:      	str	w9, [x0, #0x10]
     4a8:      	ldr	w9, [x0, #0x14]
     4ac:      	ldr	w10, [x0, #0x14]
     4b0:      	mul	w9, w9, w8
     4b4:      	eor	w9, w9, w10, lsr #13
     4b8:      	str	w9, [x0, #0x14]
     4bc:      	ldr	w9, [x0, #0x18]
     4c0:      	ldr	w10, [x0, #0x18]
     4c4:      	mul	w9, w9, w8
     4c8:      	eor	w9, w9, w10, lsr #13
     4cc:      	str	w9, [x0, #0x18]
     4d0:      	ldr	w9, [x0, #0x1c]
     4d4:      	ldr	w10, [x0, #0x1c]
     4d8:      	mul	w9, w9, w8
     4dc:      	eor	w9, w9, w10, lsr #13
     4e0:      	str	w9, [x0, #0x1c]
     4e4:      	b.ne	0x180 <.text+0x180>
     4e8:      	ret
