
.tmp/apk/assets/dsp_handler.bin:	file format elf64-littleaarch64

Disassembly of section .text:

0000000001010484 <.text>:
 1010484: 71031c1f     	cmp	w0, #0xc7
 1010488: 54002300     	b.eq	0x10108e8 <.text+0x464>
 101048c: 7102d01f     	cmp	w0, #0xb4
 1010490: 54000900     	b.eq	0x10105b0 <.text+0x12c>
 1010494: 71024c1f     	cmp	w0, #0x93
 1010498: 540027c1     	b.ne	0x1010990 <.text+0x50c>
 101049c: 7100207f     	cmp	w3, #0x8
 10104a0: 54002841     	b.ne	0x10109a8 <.text+0x524>
 10104a4: 29402448     	ldp	w8, w9, [x2]
 10104a8: 528210ab     	mov	w11, #0x1085            // =4229
 10104ac: 529e1e32     	mov	w18, #0xf0f1            // =61681
 10104b0: 72a1084b     	movk	w11, #0x842, lsl #16
 10104b4: 72be1e12     	movk	w18, #0xf0f0, lsl #16
 10104b8: 0b08050a     	add	w10, w8, w8, lsl #1
 10104bc: 531d7110     	lsl	w16, w8, #3
 10104c0: 7200011f     	tst	w8, #0x1
 10104c4: 1100154d     	add	w13, w10, #0x5
 10104c8: 4b080210     	sub	w16, w16, w8
 10104cc: 9bab7daa     	umull	x10, w13, w11
 10104d0: 29402c2f     	ldp	w15, w11, [x1]
 10104d4: 9bb27e12     	umull	x18, w16, w18
 10104d8: d360fd4e     	lsr	x14, x10, #32
 10104dc: 2941282c     	ldp	w12, w10, [x1, #0x8]
 10104e0: 4b0e01b1     	sub	w17, w13, w14
 10104e4: 4a0f2d20     	eor	w0, w9, w15, lsl #11
 10104e8: d364fe52     	lsr	x18, x18, #36
 10104ec: 0b5105ce     	add	w14, w14, w17, lsr #1
 10104f0: 528924b1     	mov	w17, #0x4925            // =18725
 10104f4: 72a49251     	movk	w17, #0x2492, lsl #16
 10104f8: 4a0f000f     	eor	w15, w0, w15
 10104fc: 4a0a0160     	eor	w0, w11, w10
 1010500: 0b4e11ad     	add	w13, w13, w14, lsr #4
 1010504: 53137d4e     	lsr	w14, w10, #19
 1010508: 9bb17d11     	umull	x17, w8, w17
 101050c: 4a0c0129     	eor	w9, w9, w12
 1010510: 2900302b     	stp	w11, w12, [x1]
 1010514: 5294e7ab     	mov	w11, #0xa73d            // =42813
 1010518: 4a4f21ce     	eor	w14, w14, w15, lsr #8
 101051c: 2a2d03ed     	mvn	w13, w13
 1010520: 4a0f014f     	eor	w15, w10, w15
 1010524: 1acd2c0d     	ror	w13, w0, w13
 1010528: d360fe31     	lsr	x17, x17, #32
 101052c: 52800100     	mov	w0, #0x8                // =8
 1010530: 4a0f01ce     	eor	w14, w14, w15
 1010534: 0b12124f     	add	w15, w18, w18, lsl #4
 1010538: 4ace65ad     	eor	w13, w13, w14, ror #25
 101053c: 4b110112     	sub	w18, w8, w17
 1010540: 2901382a     	stp	w10, w14, [x1, #0x8]
 1010544: 0b520631     	add	w17, w17, w18, lsr #1
 1010548: 4b0f020f     	sub	w15, w16, w15
 101054c: 5280082a     	mov	w10, #0x41              // =65
 1010550: 4a0901a9     	eor	w9, w13, w9
 1010554: 5293c6ed     	mov	w13, #0x9e37            // =40503
 1010558: 78001080     	sturh	w0, [x4, #0x1]
 101055c: 1acf2529     	lsr	w9, w9, w15
 1010560: 53027e2f     	lsr	w15, w17, #2
 1010564: 39000c8a     	strb	w10, [x4, #0x3]
 1010568: 1b0d7d29     	mul	w9, w9, w13
 101056c: 528da56d     	mov	w13, #0x6d2b            // =27947
 1010570: 4b0f0def     	sub	w15, w15, w15, lsl #3
 1010574: 1b0d2509     	madd	w9, w8, w13, w9
 1010578: 5283e7ad     	mov	w13, #0x1f3d            // =7997
 101057c: 0b0f010f     	add	w15, w8, w15
 1010580: 0b0d0129     	add	w9, w9, w13
 1010584: 110005ed     	add	w13, w15, #0x1
 1010588: 52000def     	eor	w15, w15, #0xf
 101058c: 1acd212d     	lsl	w13, w9, w13
 1010590: 12003d29     	and	w9, w9, #0xffff
 1010594: 1acf2529     	lsr	w9, w9, w15
 1010598: 121f39ac     	and	w12, w13, #0xfffe
 101059c: 531e010d     	ubfiz	w13, w8, #2, #1
 10105a0: 2a090189     	orr	w9, w12, w9
 10105a4: 4a0b0129     	eor	w9, w9, w11
 10105a8: 3900008d     	strb	w13, [x4]
 10105ac: 140000f2     	b	0x1010974 <.text+0x4f0>
 10105b0: 7102007f     	cmp	w3, #0x80
 10105b4: 54001f23     	b.lo	0x1010998 <.text+0x514>
 10105b8: b9400048     	ldr	w8, [x2]
 10105bc: 52892889     	mov	w9, #0x4944             // =18756
 10105c0: 72a98829     	movk	w9, #0x4c41, lsl #16
 10105c4: 6b09011f     	cmp	w8, w9
 10105c8: 54001e81     	b.ne	0x1010998 <.text+0x514>
 10105cc: b9400448     	ldr	w8, [x2, #0x4]
 10105d0: 514d1108     	sub	w8, w8, #0x344, lsl #12 // =0x344000
 10105d4: 712d091f     	cmp	w8, #0xb42
 10105d8: 54001e01     	b.ne	0x1010998 <.text+0x514>
 10105dc: a9ba7bfd     	stp	x29, x30, [sp, #-0x60]!
 10105e0: a9016ffc     	stp	x28, x27, [sp, #0x10]
 10105e4: a90267fa     	stp	x26, x25, [sp, #0x20]
 10105e8: a9035ff8     	stp	x24, x23, [sp, #0x30]
 10105ec: a90457f6     	stp	x22, x21, [sp, #0x40]
 10105f0: a9054ff4     	stp	x20, x19, [sp, #0x50]
 10105f4: 910003fd     	mov	x29, sp
 10105f8: d14013ff     	sub	sp, sp, #0x4, lsl #12   // =0x4000
 10105fc: d103c3ff     	sub	sp, sp, #0xf0
 1010600: 90ffff88     	adrp	x8, 0x1000000
 1010604: 90ffff89     	adrp	x9, 0x1000000
 1010608: 3dc00020     	ldr	q0, [x1]
 101060c: 3dc09101     	ldr	q1, [x8, #0x240]
 1010610: 3dc0a922     	ldr	q2, [x9, #0x2a0]
 1010614: 90ffff88     	adrp	x8, 0x1000000
 1010618: 90ffff89     	adrp	x9, 0x1000000
 101061c: 3dc06903     	ldr	q3, [x8, #0x1a0]
 1010620: 90ffff88     	adrp	x8, 0x1000000
 1010624: 3dc06d24     	ldr	q4, [x9, #0x1b0]
 1010628: 6ea14401     	ushl	v1.4s, v0.4s, v1.4s
 101062c: 6ea24402     	ushl	v2.4s, v0.4s, v2.4s
 1010630: 6ea34403     	ushl	v3.4s, v0.4s, v3.4s
 1010634: 90ffff89     	adrp	x9, 0x1000000
 1010638: 914007fb     	add	x27, sp, #0x1, lsl #12  // =0x1000
 101063c: 6ea44404     	ushl	v4.4s, v0.4s, v4.4s
 1010640: 5282078c     	mov	w12, #0x103c            // =4156
 1010644: 528f372b     	mov	w11, #0x79b9            // =31161
 1010648: 4ea11c41     	orr	v1.16b, v2.16b, v1.16b
 101064c: 91400bee     	add	x14, sp, #0x2, lsl #12  // =0x2000
 1010650: 2a1f03ed     	mov	w13, wzr
 1010654: 9101037b     	add	x27, x27, #0x40
 1010658: 72b3c6eb     	movk	w11, #0x9e37, lsl #16
 101065c: 910101ce     	add	x14, x14, #0x40
 1010660: 4ea31c82     	orr	v2.16b, v4.16b, v3.16b
 1010664: ad409043     	ldp	q3, q4, [x2, #0x10]
 1010668: 1280008f     	mov	w15, #-0x5              // =-5
 101066c: f91037ff     	str	xzr, [sp, #0x2068]
 1010670: f91033ff     	str	xzr, [sp, #0x2060]
 1010674: 6e211c61     	eor	v1.16b, v3.16b, v1.16b
 1010678: 6e241c42     	eor	v2.16b, v2.16b, v4.16b
 101067c: 3dc09503     	ldr	q3, [x8, #0x250]
 1010680: 3dc08124     	ldr	q4, [x9, #0x200]
 1010684: 91400be8     	add	x8, sp, #0x2, lsl #12   // =0x2000
 1010688: d100c3a9     	sub	x9, x29, #0x30
 101068c: 91010108     	add	x8, x8, #0x40
 1010690: 6e231c23     	eor	v3.16b, v1.16b, v3.16b
 1010694: 6e241c44     	eor	v4.16b, v2.16b, v4.16b
 1010698: 9140050a     	add	x10, x8, #0x1, lsl #12  // =0x1000
 101069c: 8b0c0108     	add	x8, x8, x12
 10106a0: d503201f     	nop
 10106a4: 10f7e12c     	adr	x12, 0x10002c8
 10106a8: 3d8813e3     	str	q3, [sp, #0x2040]
 10106ac: 3d8817e4     	str	q4, [sp, #0x2050]
 10106b0: aa1f03f0     	mov	x16, xzr
 10106b4: 91000611     	add	x17, x16, #0x1
 10106b8: 11001612     	add	w18, w16, #0x5
 10106bc: b87079c0     	ldr	w0, [x14, x16, lsl #2]
 10106c0: 92400a21     	and	x1, x17, #0x7
 10106c4: 92400a52     	and	x18, x18, #0x7
 10106c8: 4a1001a7     	eor	w7, w13, w16
 10106cc: b86179c1     	ldr	w1, [x14, x1, lsl #2]
 10106d0: b87279d2     	ldr	w18, [x14, x18, lsl #2]
 10106d4: 4a0d0005     	eor	w5, w0, w13
 10106d8: 0b070167     	add	w7, w11, w7
 10106dc: f100223f     	cmp	x17, #0x8
 10106e0: 4a1200a5     	eor	w5, w5, w18
 10106e4: d3505c26     	ubfx	x6, x1, #16, #8
 10106e8: 0b070000     	add	w0, w0, w7
 10106ec: 92401ca5     	and	x5, x5, #0xff
 10106f0: 0b010000     	add	w0, w0, w1
 10106f4: 38656985     	ldrb	w5, [x12, x5]
 10106f8: 38666986     	ldrb	w6, [x12, x6]
 10106fc: 2a0640a5     	orr	w5, w5, w6, lsl #16
 1010700: 531b7a46     	ubfx	w6, w18, #27, #4
 1010704: 0b050000     	add	w0, w0, w5
 1010708: 4b0601e1     	sub	w1, w15, w6
 101070c: 1ac12c00     	ror	w0, w0, w1
 1010710: 4a120012     	eor	w18, w0, w18
 1010714: b83079d2     	str	w18, [x14, x16, lsl #2]
 1010718: aa1103f0     	mov	x16, x17
 101071c: 54fffcc1     	b.ne	0x10106b4 <.text+0x230>
 1010720: b9604ff0     	ldr	w16, [sp, #0x204c]
 1010724: b9605bf1     	ldr	w17, [sp, #0x2058]
 1010728: 110005ad     	add	w13, w13, #0x1
 101072c: b96043f2     	ldr	w18, [sp, #0x2040]
 1010730: 710031bf     	cmp	w13, #0xc
 1010734: b92043f0     	str	w16, [sp, #0x2040]
 1010738: b9204ff1     	str	w17, [sp, #0x204c]
 101073c: b9205bf2     	str	w18, [sp, #0x2058]
 1010740: 54fffb81     	b.ne	0x10106b0 <.text+0x22c>
 1010744: 91400bf0     	add	x16, sp, #0x2, lsl #12  // =0x2000
 1010748: 2a1f03ed     	mov	w13, wzr
 101074c: 2a1f03ee     	mov	w14, wzr
 1010750: aa1f03ef     	mov	x15, xzr
 1010754: 91010210     	add	x16, x16, #0x40
 1010758: 924009f1     	and	x17, x15, #0x7
 101075c: 53087df2     	lsr	w18, w15, #8
 1010760: 121d05c0     	and	w0, w14, #0x18
 1010764: b8717a11     	ldr	w17, [x16, x17, lsl #2]
 1010768: 110021ce     	add	w14, w14, #0x8
 101076c: b8727a12     	ldr	w18, [x16, x18, lsl #2]
 1010770: 0b1101b1     	add	w17, w13, w17
 1010774: 11001dad     	add	w13, w13, #0x7
 1010778: 92401e31     	and	x17, x17, #0xff
 101077c: 1ac02652     	lsr	w18, w18, w0
 1010780: 8b0f0200     	add	x0, x16, x15
 1010784: 38716991     	ldrb	w17, [x12, x17]
 1010788: 910005ef     	add	x15, x15, #0x1
 101078c: f12001ff     	cmp	x15, #0x800
 1010790: 4a120231     	eor	w17, w17, w18
 1010794: 3900f011     	strb	w17, [x0, #0x3c]
 1010798: 54fffe01     	b.ne	0x1010758 <.text+0x2d4>
 101079c: 90ffff8e     	adrp	x14, 0x1000000
 10107a0: b900695f     	str	wzr, [x10, #0x68]
 10107a4: 2a1f03ed     	mov	w13, wzr
 10107a8: 3dc085c3     	ldr	q3, [x14, #0x210]
 10107ac: 90ffff8e     	adrp	x14, 0x1000000
 10107b0: f900315f     	str	xzr, [x10, #0x60]
 10107b4: 3dc0a1c4     	ldr	q4, [x14, #0x280]
 10107b8: b9005d5f     	str	wzr, [x10, #0x5c]
 10107bc: 1280008e     	mov	w14, #-0x5              // =-5
 10107c0: 6e231c21     	eor	v1.16b, v1.16b, v3.16b
 10107c4: b92067ff     	str	wzr, [sp, #0x2064]
 10107c8: 6e241c42     	eor	v2.16b, v2.16b, v4.16b
 10107cc: 3c83c141     	stur	q1, [x10, #0x3c]
 10107d0: 3c84c142     	stur	q2, [x10, #0x4c]
 10107d4: 91400bea     	add	x10, sp, #0x2, lsl #12  // =0x2000
 10107d8: 9101014a     	add	x10, x10, #0x40
 10107dc: 528081ef     	mov	w15, #0x40f             // =1039
 10107e0: 511039f0     	sub	w16, w15, #0x40e
 10107e4: 511029f1     	sub	w17, w15, #0x40a
 10107e8: b86f7952     	ldr	w18, [x10, x15, lsl #2]
 10107ec: 92400a10     	and	x16, x16, #0x7
 10107f0: 92400a31     	and	x17, x17, #0x7
 10107f4: 51103de5     	sub	w5, w15, #0x40f
 10107f8: b8707910     	ldr	w16, [x8, x16, lsl #2]
 10107fc: b8717911     	ldr	w17, [x8, x17, lsl #2]
 1010800: 4a0d0240     	eor	w0, w18, w13
 1010804: 4a0501a5     	eor	w5, w13, w5
 1010808: 4a110000     	eor	w0, w0, w17
 101080c: d3505e01     	ubfx	x1, x16, #16, #8
 1010810: 0b050165     	add	w5, w11, w5
 1010814: 92401c00     	and	x0, x0, #0xff
 1010818: 0b050252     	add	w18, w18, w5
 101081c: 38606980     	ldrb	w0, [x12, x0]
 1010820: 38616981     	ldrb	w1, [x12, x1]
 1010824: 0b100250     	add	w16, w18, w16
 1010828: 2a014000     	orr	w0, w0, w1, lsl #16
 101082c: 531b7a21     	ubfx	w1, w17, #27, #4
 1010830: 0b000210     	add	w16, w16, w0
 1010834: 4b0101d2     	sub	w18, w14, w1
 1010838: 1ad22e10     	ror	w16, w16, w18
 101083c: 4a110210     	eor	w16, w16, w17
 1010840: b82f7950     	str	w16, [x10, x15, lsl #2]
 1010844: 910005ef     	add	x15, x15, #0x1
 1010848: f1105dff     	cmp	x15, #0x417
 101084c: 54fffca1     	b.ne	0x10107e0 <.text+0x35c>
 1010850: b9708bef     	ldr	w15, [sp, #0x3088]
 1010854: b97097f0     	ldr	w16, [sp, #0x3094]
 1010858: 110005ad     	add	w13, w13, #0x1
 101085c: b9707ff1     	ldr	w17, [sp, #0x307c]
 1010860: 710031bf     	cmp	w13, #0xc
 1010864: b9307fef     	str	w15, [sp, #0x307c]
 1010868: b9308bf0     	str	w16, [sp, #0x3088]
 101086c: b93097f1     	str	w17, [sp, #0x3094]
 1010870: 54fffb61     	b.ne	0x10107dc <.text+0x358>
 1010874: 91400bf0     	add	x16, sp, #0x2, lsl #12  // =0x2000
 1010878: 52820f0f     	mov	w15, #0x1078            // =4216
 101087c: 2a1f03ea     	mov	w10, wzr
 1010880: 91010210     	add	x16, x16, #0x40
 1010884: 2a1f03ed     	mov	w13, wzr
 1010888: aa1f03ee     	mov	x14, xzr
 101088c: 8b0f020f     	add	x15, x16, x15
 1010890: 924009d0     	and	x16, x14, #0x7
 1010894: 53087dd1     	lsr	w17, w14, #8
 1010898: 121d05b2     	and	w18, w13, #0x18
 101089c: b8707910     	ldr	w16, [x8, x16, lsl #2]
 10108a0: 110021ad     	add	w13, w13, #0x8
 10108a4: b8717911     	ldr	w17, [x8, x17, lsl #2]
 10108a8: 0b100150     	add	w16, w10, w16
 10108ac: 11001d4a     	add	w10, w10, #0x7
 10108b0: 92401e10     	and	x16, x16, #0xff
 10108b4: 1ad22631     	lsr	w17, w17, w18
 10108b8: 38706990     	ldrb	w16, [x12, x16]
 10108bc: 4a110210     	eor	w16, w16, w17
 10108c0: 382e69f0     	strb	w16, [x15, x14]
 10108c4: 910005ce     	add	x14, x14, #0x1
 10108c8: f12001df     	cmp	x14, #0x800
 10108cc: 54fffe21     	b.ne	0x1010890 <.text+0x40c>
 10108d0: b940084f     	ldr	w15, [x2, #0x8]
 10108d4: b930a3ff     	str	wzr, [sp, #0x30a0]
 10108d8: 710041ff     	cmp	w15, #0x10
 10108dc: 540006a9     	b.ls	0x10109b0 <.text+0x52c>
 10108e0: 529c8040     	mov	w0, #0xe402             // =58370
 10108e4: 14000415     	b	0x1011938 <.text+0x14b4>
 10108e8: 7100207f     	cmp	w3, #0x8
 10108ec: 540005a1     	b.ne	0x10109a0 <.text+0x51c>
 10108f0: b9400048     	ldr	w8, [x2]
 10108f4: 528924a9     	mov	w9, #0x4925             // =18725
 10108f8: 5280082a     	mov	w10, #0x41              // =65
 10108fc: 72a49249     	movk	w9, #0x2492, lsl #16
 1010900: 52800100     	mov	w0, #0x8                // =8
 1010904: 39000c8a     	strb	w10, [x4, #0x3]
 1010908: 9ba97d09     	umull	x9, w8, w9
 101090c: 531e010b     	ubfiz	w11, w8, #2, #1
 1010910: 78001080     	sturh	w0, [x4, #0x1]
 1010914: 528da56c     	mov	w12, #0x6d2b            // =27947
 1010918: 7200011f     	tst	w8, #0x1
 101091c: 3900008b     	strb	w11, [x4]
 1010920: 5293c6eb     	mov	w11, #0x9e37            // =40503
 1010924: d360fd29     	lsr	x9, x9, #32
 1010928: 4b09010a     	sub	w10, w8, w9
 101092c: 0b4a0529     	add	w9, w9, w10, lsr #1
 1010930: b940044a     	ldr	w10, [x2, #0x4]
 1010934: 53027d29     	lsr	w9, w9, #2
 1010938: 1b0b7d4a     	mul	w10, w10, w11
 101093c: 5283e7ab     	mov	w11, #0x1f3d            // =7997
 1010940: 1b0c290a     	madd	w10, w8, w12, w10
 1010944: 4b090d29     	sub	w9, w9, w9, lsl #3
 1010948: 0b090109     	add	w9, w8, w9
 101094c: 0b0b014a     	add	w10, w10, w11
 1010950: 1100052b     	add	w11, w9, #0x1
 1010954: 12003d4c     	and	w12, w10, #0xffff
 1010958: 52000d29     	eor	w9, w9, #0xf
 101095c: 1acb214a     	lsl	w10, w10, w11
 1010960: 1ac92589     	lsr	w9, w12, w9
 1010964: 5294e7ab     	mov	w11, #0xa73d            // =42813
 1010968: 121f394a     	and	w10, w10, #0xfffe
 101096c: 2a090149     	orr	w9, w10, w9
 1010970: 4a0b0129     	eor	w9, w9, w11
 1010974: 5ac00528     	rev16	w8, w9
 1010978: 1a880128     	csel	w8, w9, w8, eq
 101097c: 53087d09     	lsr	w9, w8, #8
 1010980: 39001088     	strb	w8, [x4, #0x4]
 1010984: 79000c9f     	strh	wzr, [x4, #0x6]
 1010988: 39001489     	strb	w9, [x4, #0x5]
 101098c: d65f03c0     	ret
 1010990: 12800000     	mov	w0, #-0x1               // =-1
 1010994: d65f03c0     	ret
 1010998: 529c8020     	mov	w0, #0xe401             // =58369
 101099c: d65f03c0     	ret
 10109a0: 529c8240     	mov	w0, #0xe412             // =58386
 10109a4: d65f03c0     	ret
 10109a8: 529c8220     	mov	w0, #0xe411             // =58385
 10109ac: d65f03c0     	ret
 10109b0: 340064cf     	cbz	w15, 0x1011648 <.text+0x11c4>
 10109b4: 90ffff8d     	adrp	x13, 0x1000000
 10109b8: 90ffff8e     	adrp	x14, 0x1000000
 10109bc: 91400bf1     	add	x17, sp, #0x2, lsl #12  // =0x2000
 10109c0: 3dc0ada1     	ldr	q1, [x13, #0x2b0]
 10109c4: fd4161c2     	ldr	d2, [x14, #0x2c0]
 10109c8: 90ffff8d     	adrp	x13, 0x1000000
 10109cc: 90ffff8e     	adrp	x14, 0x1000000
 10109d0: 914007f6     	add	x22, sp, #0x1, lsl #12  // =0x1000
 10109d4: 5290641a     	mov	w26, #0x8320            // =33568
 10109d8: 3dc0a5a3     	ldr	q3, [x13, #0x290]
 10109dc: 3dc079c4     	ldr	q4, [x14, #0x1e0]
 10109e0: 2a1f03f3     	mov	w19, wzr
 10109e4: 5280100a     	mov	w10, #0x80              // =128
 10109e8: 52820790     	mov	w16, #0x103c            // =4156
 10109ec: 91010231     	add	x17, x17, #0x40
 10109f0: 52810872     	mov	w18, #0x843             // =2115
 10109f4: d100c3a7     	sub	x7, x29, #0x30
 10109f8: 12800095     	mov	w21, #-0x5              // =-5
 10109fc: 910102d6     	add	x22, x22, #0x40
 1010a00: 910103f7     	add	x23, sp, #0x40
 1010a04: 72bdb71a     	movk	w26, #0xedb8, lsl #16
 1010a08: f90017ff     	str	xzr, [sp, #0x28]
 1010a0c: b90013ef     	str	w15, [sp, #0x10]
 1010a10: 1100214e     	add	w14, w10, #0x8
 1010a14: 1100214d     	add	w13, w10, #0x8
 1010a18: b9003fed     	str	w13, [sp, #0x3c]
 1010a1c: 6b0e006d     	subs	w13, w3, w14
 1010a20: 540078a3     	b.lo	0x1011934 <.text+0x14b0>
 1010a24: 8b2a404e     	add	x14, x2, w10, uxtw
 1010a28: 394001c0     	ldrb	w0, [x14]
 1010a2c: 12001c0a     	and	w10, w0, #0xff
 1010a30: 7100055f     	cmp	w10, #0x1
 1010a34: 54007808     	b.hi	0x1011934 <.text+0x14b0>
 1010a38: 92401c0a     	and	x10, x0, #0xff
 1010a3c: 9bb04545     	umaddl	x5, w10, w16, x17
 1010a40: b9402caa     	ldr	w10, [x5, #0x2c]
 1010a44: 350069ca     	cbnz	w10, 0x101177c <.text+0x12f8>
 1010a48: b9003bf3     	str	w19, [sp, #0x38]
 1010a4c: 394009d3     	ldrb	w19, [x14, #0x2]
 1010a50: 39400dca     	ldrb	w10, [x14, #0x3]
 1010a54: 2a0a2271     	orr	w17, w19, w10, lsl #8
 1010a58: b94020aa     	ldr	w10, [x5, #0x20]
 1010a5c: 6b0a023f     	cmp	w17, w10
 1010a60: 540068e1     	b.ne	0x101177c <.text+0x12f8>
 1010a64: 1b127e2a     	mul	w10, w17, w18
 1010a68: 11000e70     	add	w16, w19, #0x3
 1010a6c: f9000fe0     	str	x0, [sp, #0x18]
 1010a70: 92400a10     	and	x16, x16, #0x7
 1010a74: 53107d4a     	lsr	w10, w10, #16
 1010a78: 4b0a022f     	sub	w15, w17, w10
 1010a7c: 121f39ef     	and	w15, w15, #0xfffe
 1010a80: 0b4f054a     	add	w10, w10, w15, lsr #1
 1010a84: 92400a6f     	and	x15, x19, #0x7
 1010a88: b86f78a0     	ldr	w0, [x5, x15, lsl #2]
 1010a8c: b87078af     	ldr	w15, [x5, x16, lsl #2]
 1010a90: 0b4a122a     	add	w10, w17, w10, lsr #4
 1010a94: 4a0001ef     	eor	w15, w15, w0
 1010a98: 2a2a03ea     	mvn	w10, w10
 1010a9c: 1aca2dea     	ror	w10, w15, w10
 1010aa0: b94005cf     	ldr	w15, [x14, #0x4]
 1010aa4: 4a0f014a     	eor	w10, w10, w15
 1010aa8: 528f3e6f     	mov	w15, #0x79f3            // =31219
 1010aac: 72ada56f     	movk	w15, #0x6d2b, lsl #16
 1010ab0: 110009ef     	add	w15, w15, #0x2
 1010ab4: 4a0f0152     	eor	w18, w10, w15
 1010ab8: 1282000f     	mov	w15, #-0x1001           // =-4097
 1010abc: 0b0f024f     	add	w15, w18, w15
 1010ac0: 313fedff     	cmn	w15, #0xffb
 1010ac4: 540065c3     	b.lo	0x101177c <.text+0x12f8>
 1010ac8: 394005d9     	ldrb	w25, [x14, #0x1]
 1010acc: b90028b9     	str	w25, [x5, #0x28]
 1010ad0: 360801d9     	tbz	w25, #0x1, 0x1010b08 <.text+0x684>
 1010ad4: aa1f03ee     	mov	x14, xzr
 1010ad8: 8b0e00af     	add	x15, x5, x14
 1010adc: 910081ce     	add	x14, x14, #0x20
 1010ae0: 3cc3c1e5     	ldur	q5, [x15, #0x3c]
 1010ae4: 3cc4c1e6     	ldur	q6, [x15, #0x4c]
 1010ae8: 9120f1f0     	add	x16, x15, #0x83c
 1010aec: 912131ef     	add	x15, x15, #0x84c
 1010af0: f12001df     	cmp	x14, #0x800
 1010af4: 3d800205     	str	q5, [x16]
 1010af8: 3d8001e6     	str	q6, [x15]
 1010afc: 54fffee1     	b.ne	0x1010ad8 <.text+0x654>
 1010b00: b94024ae     	ldr	w14, [x5, #0x24]
 1010b04: b90038ae     	str	w14, [x5, #0x38]
 1010b08: 36000319     	tbz	w25, #0x0, 0x1010b68 <.text+0x6e4>
 1010b0c: 2a1103e1     	mov	w1, w17
 1010b10: 2a1f03ee     	mov	w14, wzr
 1010b14: 2a1f03ef     	mov	w15, wzr
 1010b18: aa1f03f0     	mov	x16, xzr
 1010b1c: 9100f0a6     	add	x6, x5, #0x3c
 1010b20: 92400a11     	and	x17, x16, #0x7
 1010b24: 53087e14     	lsr	w20, w16, #8
 1010b28: 121d05f8     	and	w24, w15, #0x18
 1010b2c: b87178b1     	ldr	w17, [x5, x17, lsl #2]
 1010b30: 110021ef     	add	w15, w15, #0x8
 1010b34: b87478b4     	ldr	w20, [x5, x20, lsl #2]
 1010b38: 0b1101d1     	add	w17, w14, w17
 1010b3c: 11001dce     	add	w14, w14, #0x7
 1010b40: 92401e31     	and	x17, x17, #0xff
 1010b44: 1ad82694     	lsr	w20, w20, w24
 1010b48: 38716991     	ldrb	w17, [x12, x17]
 1010b4c: 4a140231     	eor	w17, w17, w20
 1010b50: 383068d1     	strb	w17, [x6, x16]
 1010b54: 91000610     	add	x16, x16, #0x1
 1010b58: f120021f     	cmp	x16, #0x800
 1010b5c: 54fffe21     	b.ne	0x1010b20 <.text+0x69c>
 1010b60: 2a0103f1     	mov	w17, w1
 1010b64: b90024bf     	str	wzr, [x5, #0x24]
 1010b68: 6b0d025f     	cmp	w18, w13
 1010b6c: 5280002d     	mov	w13, #0x1               // =1
 1010b70: b9002cad     	str	w13, [x5, #0x2c]
 1010b74: 54006048     	b.hi	0x101177c <.text+0x12f8>
 1010b78: 5293e76d     	mov	w13, #0x9f3b            // =40763
 1010b7c: b94000b8     	ldr	w24, [x5]
 1010b80: b9401cb0     	ldr	w16, [x5, #0x1c]
 1010b84: 72a08bad     	movk	w13, #0x45d, lsl #16
 1010b88: 3cc040a7     	ldur	q7, [x5, #0x4]
 1010b8c: fc4140b0     	ldur	d16, [x5, #0x14]
 1010b90: 1b0d4a2d     	madd	w13, w17, w13, w18
 1010b94: aa1f03ef     	mov	x15, xzr
 1010b98: b90037f9     	str	w25, [sp, #0x34]
 1010b9c: b90017f1     	str	w17, [sp, #0x14]
 1010ba0: 4e040da5     	dup	v5.4s, w13
 1010ba4: 4a0d030e     	eor	w14, w24, w13
 1010ba8: 11001dad     	add	w13, w13, #0x7
 1010bac: 4a0d020d     	eor	w13, w16, w13
 1010bb0: b930836e     	str	w14, [x27, #0x3080]
 1010bb4: b9001d2d     	str	w13, [x9, #0x1c]
 1010bb8: b94018ad     	ldr	w13, [x5, #0x18]
 1010bbc: 4ea184a6     	add	v6.4s, v5.4s, v1.4s
 1010bc0: 0ea284a5     	add	v5.2s, v5.2s, v2.2s
 1010bc4: 290443ed     	stp	w13, w16, [sp, #0x20]
 1010bc8: b9403fed     	ldr	w13, [sp, #0x3c]
 1010bcc: 6e261ce6     	eor	v6.16b, v7.16b, v6.16b
 1010bd0: 2e251e05     	eor	v5.8b, v16.8b, v5.8b
 1010bd4: 8b2d404e     	add	x14, x2, w13, uxtw
 1010bd8: 3c804126     	stur	q6, [x9, #0x4]
 1010bdc: fc014125     	stur	d5, [x9, #0x14]
 1010be0: 1400001b     	b	0x1010c4c <.text+0x7c8>
 1010be4: 11000ded     	add	w13, w15, #0x3
 1010be8: 924009f0     	and	x16, x15, #0x7
 1010bec: 531d05f1     	ubfiz	w17, w15, #3, #2
 1010bf0: 924009ad     	and	x13, x13, #0x7
 1010bf4: b87078f0     	ldr	w16, [x7, x16, lsl #2]
 1010bf8: 386f69c6     	ldrb	w6, [x14, x15]
 1010bfc: b86d78ed     	ldr	w13, [x7, x13, lsl #2]
 1010c00: 1ad12610     	lsr	w16, w16, w17
 1010c04: 110015f1     	add	w17, w15, #0x5
 1010c08: 0b0f01ad     	add	w13, w13, w15
 1010c0c: 92400a31     	and	x17, x17, #0x7
 1010c10: 92401dad     	and	x13, x13, #0xff
 1010c14: 4a060210     	eor	w16, w16, w6
 1010c18: 386d698d     	ldrb	w13, [x12, x13]
 1010c1c: 4a1001ad     	eor	w13, w13, w16
 1010c20: b87178f0     	ldr	w16, [x7, x17, lsl #2]
 1010c24: 382f6acd     	strb	w13, [x22, x15]
 1010c28: 2a2603ed     	mvn	w13, w6
 1010c2c: 0b0f00c6     	add	w6, w6, w15
 1010c30: 910005ef     	add	x15, x15, #0x1
 1010c34: 0b1000d0     	add	w16, w6, w16
 1010c38: 321d05ad     	orr	w13, w13, #0x18
 1010c3c: eb1201ff     	cmp	x15, x18
 1010c40: 1acd2e0d     	ror	w13, w16, w13
 1010c44: b83178ed     	str	w13, [x7, x17, lsl #2]
 1010c48: 54000d60     	b.eq	0x1010df4 <.text+0x970>
 1010c4c: 72000dff     	tst	w15, #0xf
 1010c50: 54fffca1     	b.ne	0x1010be4 <.text+0x760>
 1010c54: 528f372d     	mov	w13, #0x79b9            // =31161
 1010c58: aa1f03f0     	mov	x16, xzr
 1010c5c: 72b3c6ed     	movk	w13, #0x9e37, lsl #16
 1010c60: 91000611     	add	x17, x16, #0x1
 1010c64: 11001606     	add	w6, w16, #0x5
 1010c68: b87078f9     	ldr	w25, [x7, x16, lsl #2]
 1010c6c: 92400a34     	and	x20, x17, #0x7
 1010c70: 924008c6     	and	x6, x6, #0x7
 1010c74: f100223f     	cmp	x17, #0x8
 1010c78: b87478f4     	ldr	w20, [x7, x20, lsl #2]
 1010c7c: b86678e6     	ldr	w6, [x7, x6, lsl #2]
 1010c80: d3505e9c     	ubfx	x28, x20, #16, #8
 1010c84: 4a06033e     	eor	w30, w25, w6
 1010c88: 0b140334     	add	w20, w25, w20
 1010c8c: 92401fde     	and	x30, x30, #0xff
 1010c90: 387c699c     	ldrb	w28, [x12, x28]
 1010c94: 387e6999     	ldrb	w25, [x12, x30]
 1010c98: 531b78de     	ubfx	w30, w6, #27, #4
 1010c9c: 0b1c4294     	add	w20, w20, w28, lsl #16
 1010ca0: 0b1901b9     	add	w25, w13, w25
 1010ca4: 4b1e02bc     	sub	w28, w21, w30
 1010ca8: 110005ad     	add	w13, w13, #0x1
 1010cac: 0b140334     	add	w20, w25, w20
 1010cb0: 1adc2e94     	ror	w20, w20, w28
 1010cb4: 4a060286     	eor	w6, w20, w6
 1010cb8: b83078e6     	str	w6, [x7, x16, lsl #2]
 1010cbc: aa1103f0     	mov	x16, x17
 1010cc0: 54fffd01     	b.ne	0x1010c60 <.text+0x7dc>
 1010cc4: b9400d30     	ldr	w16, [x9, #0xc]
 1010cc8: b9401931     	ldr	w17, [x9, #0x18]
 1010ccc: aa1f03ed     	mov	x13, xzr
 1010cd0: b9400126     	ldr	w6, [x9]
 1010cd4: b9000130     	str	w16, [x9]
 1010cd8: b9000d31     	str	w17, [x9, #0xc]
 1010cdc: b9001926     	str	w6, [x9, #0x18]
 1010ce0: 110015b0     	add	w16, w13, #0x5
 1010ce4: 910005b1     	add	x17, x13, #0x1
 1010ce8: b86d78e6     	ldr	w6, [x7, x13, lsl #2]
 1010cec: 92400a10     	and	x16, x16, #0x7
 1010cf0: 92400a34     	and	x20, x17, #0x7
 1010cf4: 520001be     	eor	w30, w13, #0x1
 1010cf8: b87078f0     	ldr	w16, [x7, x16, lsl #2]
 1010cfc: b87478f4     	ldr	w20, [x7, x20, lsl #2]
 1010d00: 0b1e017e     	add	w30, w11, w30
 1010d04: f100223f     	cmp	x17, #0x8
 1010d08: 4a1000d9     	eor	w25, w6, w16
 1010d0c: d3505e9c     	ubfx	x28, x20, #16, #8
 1010d10: 0b1e00c6     	add	w6, w6, w30
 1010d14: 12001f39     	and	w25, w25, #0xff
 1010d18: 0b1400c6     	add	w6, w6, w20
 1010d1c: d2400339     	eor	x25, x25, #0x1
 1010d20: 387c699c     	ldrb	w28, [x12, x28]
 1010d24: 38796999     	ldrb	w25, [x12, x25]
 1010d28: 2a1c4339     	orr	w25, w25, w28, lsl #16
 1010d2c: 531b7a1c     	ubfx	w28, w16, #27, #4
 1010d30: 0b1900c6     	add	w6, w6, w25
 1010d34: 4b1c02b4     	sub	w20, w21, w28
 1010d38: 1ad42cc6     	ror	w6, w6, w20
 1010d3c: 4a1000d0     	eor	w16, w6, w16
 1010d40: b82d78f0     	str	w16, [x7, x13, lsl #2]
 1010d44: aa1103ed     	mov	x13, x17
 1010d48: 54fffcc1     	b.ne	0x1010ce0 <.text+0x85c>
 1010d4c: b9400d2d     	ldr	w13, [x9, #0xc]
 1010d50: b9401930     	ldr	w16, [x9, #0x18]
 1010d54: b9400131     	ldr	w17, [x9]
 1010d58: b900012d     	str	w13, [x9]
 1010d5c: b9000d30     	str	w16, [x9, #0xc]
 1010d60: b9001931     	str	w17, [x9, #0x18]
 1010d64: 3607f413     	tbz	w19, #0x0, 0x1010be4 <.text+0x760>
 1010d68: aa1f03ed     	mov	x13, xzr
 1010d6c: 110015b0     	add	w16, w13, #0x5
 1010d70: 910005b1     	add	x17, x13, #0x1
 1010d74: b86d78e6     	ldr	w6, [x7, x13, lsl #2]
 1010d78: 92400a10     	and	x16, x16, #0x7
 1010d7c: 92400a34     	and	x20, x17, #0x7
 1010d80: 521f01be     	eor	w30, w13, #0x2
 1010d84: b87078f0     	ldr	w16, [x7, x16, lsl #2]
 1010d88: b87478f4     	ldr	w20, [x7, x20, lsl #2]
 1010d8c: 0b1e017e     	add	w30, w11, w30
 1010d90: f100223f     	cmp	x17, #0x8
 1010d94: 4a1000d9     	eor	w25, w6, w16
 1010d98: d3505e9c     	ubfx	x28, x20, #16, #8
 1010d9c: 0b1e00c6     	add	w6, w6, w30
 1010da0: 12001f39     	and	w25, w25, #0xff
 1010da4: 0b1400c6     	add	w6, w6, w20
 1010da8: d27f0339     	eor	x25, x25, #0x2
 1010dac: 387c699c     	ldrb	w28, [x12, x28]
 1010db0: 38796999     	ldrb	w25, [x12, x25]
 1010db4: 2a1c4339     	orr	w25, w25, w28, lsl #16
 1010db8: 531b7a1c     	ubfx	w28, w16, #27, #4
 1010dbc: 0b1900c6     	add	w6, w6, w25
 1010dc0: 4b1c02b4     	sub	w20, w21, w28
 1010dc4: 1ad42cc6     	ror	w6, w6, w20
 1010dc8: 4a1000d0     	eor	w16, w6, w16
 1010dcc: b82d78f0     	str	w16, [x7, x13, lsl #2]
 1010dd0: aa1103ed     	mov	x13, x17
 1010dd4: 54fffcc1     	b.ne	0x1010d6c <.text+0x8e8>
 1010dd8: b9400d2d     	ldr	w13, [x9, #0xc]
 1010ddc: b9401930     	ldr	w16, [x9, #0x18]
 1010de0: b9400131     	ldr	w17, [x9]
 1010de4: b900012d     	str	w13, [x9]
 1010de8: b9000d30     	str	w16, [x9, #0xc]
 1010dec: b9001931     	str	w17, [x9, #0x18]
 1010df0: 17ffff7d     	b	0x1010be4 <.text+0x760>
 1010df4: 71001a5f     	cmp	w18, #0x6
 1010df8: 54004ba3     	b.lo	0x101176c <.text+0x12e8>
 1010dfc: 796083f4     	ldrh	w20, [sp, #0x1040]
 1010e00: 7140069f     	cmp	w20, #0x1, lsl #12      // =0x1000
 1010e04: 54004b48     	b.hi	0x101176c <.text+0x12e8>
 1010e08: b840236d     	ldur	w13, [x27, #0x2]
 1010e0c: 2a1f03f9     	mov	w25, wzr
 1010e10: 528000d0     	mov	w16, #0x6               // =6
 1010e14: b90033ed     	str	w13, [sp, #0x30]
 1010e18: 528f3e6d     	mov	w13, #0x79f3            // =31219
 1010e1c: 72ada56d     	movk	w13, #0x6d2b, lsl #16
 1010e20: 6b0d015f     	cmp	w10, w13
 1010e24: 540015a0     	b.eq	0x10110d8 <.text+0xc54>
 1010e28: 34001594     	cbz	w20, 0x10110d8 <.text+0xc54>
 1010e2c: b94024ae     	ldr	w14, [x5, #0x24]
 1010e30: 2a1f03ed     	mov	w13, wzr
 1010e34: 9100f0aa     	add	x10, x5, #0x3c
 1010e38: 12003f18     	and	w24, w24, #0xffff
 1010e3c: 12001c1e     	and	w30, w0, #0xff
 1010e40: b9000ffe     	str	w30, [sp, #0xc]
 1010e44: 0b1301d1     	add	w17, w14, w19
 1010e48: 8b3042cf     	add	x15, x22, w16, uxtw
 1010e4c: 1100061c     	add	w28, w16, #0x1
 1010e50: 92401e31     	and	x17, x17, #0xff
 1010e54: 38716991     	ldrb	w17, [x12, x17]
 1010e58: 394001e0     	ldrb	w0, [x15]
 1010e5c: 4a1e0231     	eor	w17, w17, w30
 1010e60: 4a000226     	eor	w6, w17, w0
 1010e64: 37380366     	tbnz	w6, #0x7, 0x1010ed0 <.text+0xa4c>
 1010e68: 110004cf     	add	w15, w6, #0x1
 1010e6c: 0b1c01f1     	add	w17, w15, w28
 1010e70: 0b0d01e0     	add	w0, w15, w13
 1010e74: 6b12023f     	cmp	w17, w18
 1010e78: 7a549002     	ccmp	w0, w20, #0x2, ls
 1010e7c: 54004788     	b.hi	0x101176c <.text+0x12e8>
 1010e80: 71003cdf     	cmp	w6, #0xf
 1010e84: 54000802     	b.hs	0x1010f84 <.text+0xb00>
 1010e88: 2a0e03e0     	mov	w0, w14
 1010e8c: 2a1c03f0     	mov	w16, w28
 1010e90: 2a0d03f9     	mov	w25, w13
 1010e94: 2a0f03e6     	mov	w6, w15
 1010e98: 2a0003ed     	mov	w13, w0
 1010e9c: 38704acf     	ldrb	w15, [x22, w16, uxtw]
 1010ea0: 710004c6     	subs	w6, w6, #0x1
 1010ea4: 92401dae     	and	x14, x13, #0xff
 1010ea8: 11000610     	add	w16, w16, #0x1
 1010eac: 924029ad     	and	x13, x13, #0x7ff
 1010eb0: 386e698e     	ldrb	w14, [x12, x14]
 1010eb4: 11000400     	add	w0, w0, #0x1
 1010eb8: 4a0f01ce     	eor	w14, w14, w15
 1010ebc: 38394aee     	strb	w14, [x23, w25, uxtw]
 1010ec0: 11000739     	add	w25, w25, #0x1
 1010ec4: 382d694e     	strb	w14, [x10, x13]
 1010ec8: 54fffe81     	b.ne	0x1010e98 <.text+0xa14>
 1010ecc: 14000026     	b	0x1010f64 <.text+0xae0>
 1010ed0: 71027cdf     	cmp	w6, #0x9f
 1010ed4: 540044c8     	b.hi	0x101176c <.text+0x12e8>
 1010ed8: 11000e10     	add	w16, w16, #0x3
 1010edc: 6b12021f     	cmp	w16, w18
 1010ee0: 54004468     	b.hi	0x101176c <.text+0x12e8>
 1010ee4: 387c4ad1     	ldrb	w17, [x22, w28, uxtw]
 1010ee8: 394009ef     	ldrb	w15, [x15, #0x2]
 1010eec: 529c80a0     	mov	w0, #0xe405             // =58373
 1010ef0: 2a0f222f     	orr	w15, w17, w15, lsl #8
 1010ef4: 12003dd1     	and	w17, w14, #0xffff
 1010ef8: 4a1801ef     	eor	w15, w15, w24
 1010efc: 6b1101ff     	cmp	w15, w17
 1010f00: 540051c0     	b.eq	0x1011938 <.text+0x14b4>
 1010f04: 4a1101f9     	eor	w25, w15, w17
 1010f08: 7120033f     	cmp	w25, #0x800
 1010f0c: 54005168     	b.hi	0x1011938 <.text+0x14b4>
 1010f10: 120010cf     	and	w15, w6, #0x1f
 1010f14: 11000de6     	add	w6, w15, #0x3
 1010f18: 0b0d00d1     	add	w17, w6, w13
 1010f1c: 6b14023f     	cmp	w17, w20
 1010f20: 540050c8     	b.hi	0x1011938 <.text+0x14b4>
 1010f24: 710035ff     	cmp	w15, #0xd
 1010f28: 54000822     	b.hs	0x101102c <.text+0xba8>
 1010f2c: 4b1903ef     	neg	w15, w25
 1010f30: 2a0e03e0     	mov	w0, w14
 1010f34: 2a0d03f9     	mov	w25, w13
 1010f38: 0b0001ee     	add	w14, w15, w0
 1010f3c: 2a0003ed     	mov	w13, w0
 1010f40: 710004c6     	subs	w6, w6, #0x1
 1010f44: 924029ce     	and	x14, x14, #0x7ff
 1010f48: 924029b1     	and	x17, x13, #0x7ff
 1010f4c: 110005a0     	add	w0, w13, #0x1
 1010f50: 386e694e     	ldrb	w14, [x10, x14]
 1010f54: 38394aee     	strb	w14, [x23, w25, uxtw]
 1010f58: 11000739     	add	w25, w25, #0x1
 1010f5c: 3831694e     	strb	w14, [x10, x17]
 1010f60: 54fffec1     	b.ne	0x1010f38 <.text+0xab4>
 1010f64: 6b14033f     	cmp	w25, w20
 1010f68: b90024a0     	str	w0, [x5, #0x24]
 1010f6c: 54000b62     	b.hs	0x10110d8 <.text+0xc54>
 1010f70: 6b12021f     	cmp	w16, w18
 1010f74: 2a0003ee     	mov	w14, w0
 1010f78: 2a1903ed     	mov	w13, w25
 1010f7c: 54fff643     	b.lo	0x1010e44 <.text+0x9c0>
 1010f80: 14000056     	b	0x10110d8 <.text+0xc54>
 1010f84: 12800031     	mov	w17, #-0x2              // =-2
 1010f88: 2b0601bf     	cmn	w13, w6
 1010f8c: 4b100231     	sub	w17, w17, w16
 1010f90: 1a9f37f0     	cset	w16, hs
 1010f94: 6b06023f     	cmp	w17, w6
 1010f98: 54fff783     	b.lo	0x1010e88 <.text+0xa04>
 1010f9c: 52801ff1     	mov	w17, #0xff              // =255
 1010fa0: 0a2e0231     	bic	w17, w17, w14
 1010fa4: 6b1100df     	cmp	w6, w17
 1010fa8: 54fff708     	b.hi	0x1010e88 <.text+0xa04>
 1010fac: 3707f6f0     	tbnz	w16, #0x0, 0x1010e88 <.text+0xa04>
 1010fb0: 520029d0     	eor	w16, w14, #0x7ff
 1010fb4: 12002a10     	and	w16, w16, #0x7ff
 1010fb8: 6b06021f     	cmp	w16, w6
 1010fbc: 54fff663     	b.lo	0x1010e88 <.text+0xa04>
 1010fc0: 2a1803fe     	mov	w30, w24
 1010fc4: 121c0df8     	and	w24, w15, #0xf0
 1010fc8: 12000de6     	and	w6, w15, #0xf
 1010fcc: 0b1801c0     	add	w0, w14, w24
 1010fd0: 0b180390     	add	w16, w28, w24
 1010fd4: 0b1801b9     	add	w25, w13, w24
 1010fd8: 121c0df1     	and	w17, w15, #0xf0
 1010fdc: 2a0e03fb     	mov	w27, w14
 1010fe0: 3cfc4ac5     	ldr	q5, [x22, w28, uxtw]
 1010fe4: 71004231     	subs	w17, w17, #0x10
 1010fe8: 92401f61     	and	x1, x27, #0xff
 1010fec: 1100439c     	add	w28, w28, #0x10
 1010ff0: 110041ce     	add	w14, w14, #0x10
 1010ff4: 3ce16986     	ldr	q6, [x12, x1]
 1010ff8: 92402b61     	and	x1, x27, #0x7ff
 1010ffc: 6e251cc5     	eor	v5.16b, v6.16b, v5.16b
 1011000: 3cad4ae5     	str	q5, [x23, w13, uxtw]
 1011004: 110041ad     	add	w13, w13, #0x10
 1011008: 3ca16945     	str	q5, [x10, x1]
 101100c: 54fffe81     	b.ne	0x1010fdc <.text+0xb58>
 1011010: 6b1801ff     	cmp	w15, w24
 1011014: 914007fb     	add	x27, sp, #0x1, lsl #12  // =0x1000
 1011018: 2a1e03f8     	mov	w24, w30
 101101c: b9400ffe     	ldr	w30, [sp, #0xc]
 1011020: 9101037b     	add	x27, x27, #0x40
 1011024: 54fff3a1     	b.ne	0x1010e98 <.text+0xa14>
 1011028: 17ffffcf     	b	0x1010f64 <.text+0xae0>
 101102c: 110009ef     	add	w15, w15, #0x2
 1011030: 520029c0     	eor	w0, w14, #0x7ff
 1011034: 12002801     	and	w1, w0, #0x7ff
 1011038: 2b0f01bf     	cmn	w13, w15
 101103c: 1a9f37f1     	cset	w17, hs
 1011040: 6b0f003f     	cmp	w1, w15
 1011044: 54fff743     	b.lo	0x1010f2c <.text+0xaa8>
 1011048: 0b190000     	add	w0, w0, w25
 101104c: 12002800     	and	w0, w0, #0x7ff
 1011050: 6b0f001f     	cmp	w0, w15
 1011054: 54fff6c3     	b.lo	0x1010f2c <.text+0xaa8>
 1011058: 3707f6b1     	tbnz	w17, #0x0, 0x1010f2c <.text+0xaa8>
 101105c: 4b1901cf     	sub	w15, w14, w25
 1011060: 120029d1     	and	w17, w14, #0x7ff
 1011064: 924029e0     	and	x0, x15, #0x7ff
 1011068: cb000231     	sub	x17, x17, x0
 101106c: f100423f     	cmp	x17, #0x10
 1011070: 54fff5e3     	b.lo	0x1010f2c <.text+0xaa8>
 1011074: 924029f1     	and	x17, x15, #0x7ff
 1011078: 121c04cf     	and	w15, w6, #0x30
 101107c: 3cf16945     	ldr	q5, [x10, x17]
 1011080: 924029d1     	and	x17, x14, #0x7ff
 1011084: 710041ff     	cmp	w15, #0x10
 1011088: 3cad4ae5     	str	q5, [x23, w13, uxtw]
 101108c: 3cb16945     	str	q5, [x10, x17]
 1011090: 54000120     	b.eq	0x10110b4 <.text+0xc30>
 1011094: 110041d1     	add	w17, w14, #0x10
 1011098: 110041a1     	add	w1, w13, #0x10
 101109c: 4b190220     	sub	w0, w17, w25
 10110a0: 92402a31     	and	x17, x17, #0x7ff
 10110a4: 92402800     	and	x0, x0, #0x7ff
 10110a8: 3ce06945     	ldr	q5, [x10, x0]
 10110ac: 3ca14ae5     	str	q5, [x23, w1, uxtw]
 10110b0: 3cb16945     	str	q5, [x10, x17]
 10110b4: 6b0f00df     	cmp	w6, w15
 10110b8: 0b0f01ce     	add	w14, w14, w15
 10110bc: 0b0f01ad     	add	w13, w13, w15
 10110c0: 54000081     	b.ne	0x10110d0 <.text+0xc4c>
 10110c4: 2a0e03e0     	mov	w0, w14
 10110c8: 2a0d03f9     	mov	w25, w13
 10110cc: 17ffffa6     	b	0x1010f64 <.text+0xae0>
 10110d0: 12000cc6     	and	w6, w6, #0xf
 10110d4: 17ffff96     	b	0x1010f2c <.text+0xaa8>
 10110d8: 6b14033f     	cmp	w25, w20
 10110dc: 529c80a0     	mov	w0, #0xe405             // =58373
 10110e0: 540042c1     	b.ne	0x1011938 <.text+0x14b4>
 10110e4: 52883201     	mov	w1, #0x4190             // =16784
 10110e8: 6b12021f     	cmp	w16, w18
 10110ec: 12800058     	mov	w24, #-0x3              // =-3
 10110f0: 72aedb81     	movk	w1, #0x76dc, lsl #16
 10110f4: 54004221     	b.ne	0x1011938 <.text+0x14b4>
 10110f8: 34000494     	cbz	w20, 0x1011188 <.text+0xd04>
 10110fc: b9403bf3     	ldr	w19, [sp, #0x38]
 1011100: b94033e6     	ldr	w6, [sp, #0x30]
 1011104: 1280000e     	mov	w14, #-0x1              // =-1
 1011108: 910103ea     	add	x10, sp, #0x40
 101110c: aa1403ed     	mov	x13, x20
 1011110: 3840154f     	ldrb	w15, [x10], #0x1
 1011114: f10005ad     	subs	x13, x13, #0x1
 1011118: 4a0f01ce     	eor	w14, w14, w15
 101111c: 4e040dc5     	dup	v5.4s, w14
 1011120: 130001cf     	sbfx	w15, w14, #0, #1
 1011124: 530205d0     	lsl	w16, w14, #30
 1011128: 0a1a01ef     	and	w15, w15, w26
 101112c: 4e231ca5     	and	v5.16b, v5.16b, v3.16b
 1011130: 4a4e05ee     	eor	w14, w15, w14, lsr #1
 1011134: 0a907f4f     	and	w15, w26, w16, asr #31
 1011138: 4a4e05ef     	eor	w15, w15, w14, lsr #1
 101113c: 530615ce     	lsl	w14, w14, #26
 1011140: 4ea098a5     	cmeq	v5.4s, v5.4s, #0
 1011144: 530615f0     	lsl	w16, w15, #26
 1011148: 0a8e7c2e     	and	w14, w1, w14, asr #31
 101114c: 4e651c85     	bic	v5.16b, v4.16b, v5.16b
 1011150: 0a907f50     	and	w16, w26, w16, asr #31
 1011154: 4a4f1a0f     	eor	w15, w16, w15, lsr #6
 1011158: 6e0540a6     	ext	v6.16b, v5.16b, v5.16b, #0x8
 101115c: 2e261ca5     	eor	v5.8b, v5.8b, v6.8b
 1011160: 9e6600b1     	fmov	x17, d5
 1011164: d360fe30     	lsr	x16, x17, #32
 1011168: 4a0e022e     	eor	w14, w17, w14
 101116c: 4a0f01ce     	eor	w14, w14, w15
 1011170: 4a1001ce     	eor	w14, w14, w16
 1011174: 54fffce1     	b.ne	0x1011110 <.text+0xc8c>
 1011178: 4a0601ca     	eor	w10, w14, w6
 101117c: 3100055f     	cmn	w10, #0x1
 1011180: 540000c0     	b.eq	0x1011198 <.text+0xd14>
 1011184: 1400017a     	b	0x101176c <.text+0x12e8>
 1011188: b9403bf3     	ldr	w19, [sp, #0x38]
 101118c: b94033ea     	ldr	w10, [sp, #0x30]
 1011190: 35003d4a     	cbnz	w10, 0x1011938 <.text+0x14b4>
 1011194: 2a1f03e6     	mov	w6, wzr
 1011198: 5280006a     	mov	w10, #0x3               // =3
 101119c: 290650a6     	stp	w6, w20, [x5, #0x30]
 10111a0: b9002caa     	str	w10, [x5, #0x2c]
 10111a4: 350006f3     	cbnz	w19, 0x1011280 <.text+0xdfc>
 10111a8: 39412fea     	ldrb	w10, [sp, #0x4b]
 10111ac: 529c80e0     	mov	w0, #0xe407             // =58375
 10111b0: 7100295f     	cmp	w10, #0xa
 10111b4: 54003c21     	b.ne	0x1011938 <.text+0x14b4>
 10111b8: 7100329f     	cmp	w20, #0xc
 10111bc: 54003be3     	b.lo	0x1011938 <.text+0x14b4>
 10111c0: b94043ea     	ldr	w10, [sp, #0x40]
 10111c4: 528a886d     	mov	w13, #0x5443            // =21571
 10111c8: 72a6ab0d     	movk	w13, #0x3558, lsl #16
 10111cc: 6b0d015f     	cmp	w10, w13
 10111d0: 54003b41     	b.ne	0x1011938 <.text+0x14b4>
 10111d4: f9400fea     	ldr	x10, [sp, #0x18]
 10111d8: 72001d5f     	tst	w10, #0xff
 10111dc: 54003ae1     	b.ne	0x1011938 <.text+0x14b4>
 10111e0: 394113ea     	ldrb	w10, [sp, #0x44]
 10111e4: 12001d4a     	and	w10, w10, #0xff
 10111e8: 7100e95f     	cmp	w10, #0x3a
 10111ec: 54003a61     	b.ne	0x1011938 <.text+0x14b4>
 10111f0: 39411fea     	ldrb	w10, [sp, #0x47]
 10111f4: 7100e95f     	cmp	w10, #0x3a
 10111f8: 54003a01     	b.ne	0x1011938 <.text+0x14b4>
 10111fc: 394117ea     	ldrb	w10, [sp, #0x45]
 1011200: 5101054d     	sub	w13, w10, #0x41
 1011204: 710015bf     	cmp	w13, #0x5
 1011208: 54003988     	b.hi	0x1011938 <.text+0x14b4>
 101120c: 39411bed     	ldrb	w13, [sp, #0x46]
 1011210: 5100c1ad     	sub	w13, w13, #0x30
 1011214: 710025bf     	cmp	w13, #0x9
 1011218: 54003908     	b.hi	0x1011938 <.text+0x14b4>
 101121c: 394123ee     	ldrb	w14, [sp, #0x48]
 1011220: 5100c1cf     	sub	w15, w14, #0x30
 1011224: 710025ff     	cmp	w15, #0x9
 1011228: 54003888     	b.hi	0x1011938 <.text+0x14b4>
 101122c: 394127ef     	ldrb	w15, [sp, #0x49]
 1011230: 5100c1f0     	sub	w16, w15, #0x30
 1011234: 7100261f     	cmp	w16, #0x9
 1011238: 54003808     	b.hi	0x1011938 <.text+0x14b4>
 101123c: 39412bf0     	ldrb	w16, [sp, #0x4a]
 1011240: 5100c211     	sub	w17, w16, #0x30
 1011244: 7100263f     	cmp	w17, #0x9
 1011248: 54003788     	b.hi	0x1011938 <.text+0x14b4>
 101124c: 52800151     	mov	w17, #0xa               // =10
 1011250: 531c6d4a     	lsl	w10, w10, #4
 1011254: b9403bf3     	ldr	w19, [sp, #0x38]
 1011258: 1b117def     	mul	w15, w15, w17
 101125c: 52800c91     	mov	w17, #0x64              // =100
 1011260: 1b113dce     	madd	w14, w14, w17, w15
 1011264: 510dc14a     	sub	w10, w10, #0x370
 1011268: 128299ef     	mov	w15, #-0x14d0           // =-5328
 101126c: 0b0f020f     	add	w15, w16, w15
 1011270: 2a0d014a     	orr	w10, w10, w13
 1011274: b9002bea     	str	w10, [sp, #0x28]
 1011278: 0b0f01ca     	add	w10, w14, w15
 101127c: b9002fea     	str	w10, [sp, #0x2c]
 1011280: 34000414     	cbz	w20, 0x1011300 <.text+0xe7c>
 1011284: 1280000e     	mov	w14, #-0x1              // =-1
 1011288: 910103ea     	add	x10, sp, #0x40
 101128c: aa1403ed     	mov	x13, x20
 1011290: 3840154f     	ldrb	w15, [x10], #0x1
 1011294: f10005ad     	subs	x13, x13, #0x1
 1011298: 4a0f01ce     	eor	w14, w14, w15
 101129c: 4e040dc5     	dup	v5.4s, w14
 10112a0: 130001cf     	sbfx	w15, w14, #0, #1
 10112a4: 530205d0     	lsl	w16, w14, #30
 10112a8: 0a1a01ef     	and	w15, w15, w26
 10112ac: 4e231ca5     	and	v5.16b, v5.16b, v3.16b
 10112b0: 4a4e05ee     	eor	w14, w15, w14, lsr #1
 10112b4: 0a907f4f     	and	w15, w26, w16, asr #31
 10112b8: 4a4e05ef     	eor	w15, w15, w14, lsr #1
 10112bc: 530615ce     	lsl	w14, w14, #26
 10112c0: 4ea098a5     	cmeq	v5.4s, v5.4s, #0
 10112c4: 530615f0     	lsl	w16, w15, #26
 10112c8: 0a8e7c2e     	and	w14, w1, w14, asr #31
 10112cc: 4e651c85     	bic	v5.16b, v4.16b, v5.16b
 10112d0: 0a907f50     	and	w16, w26, w16, asr #31
 10112d4: 4a4f1a0f     	eor	w15, w16, w15, lsr #6
 10112d8: 6e0540a6     	ext	v6.16b, v5.16b, v5.16b, #0x8
 10112dc: 2e261ca5     	eor	v5.8b, v5.8b, v6.8b
 10112e0: 9e6600b1     	fmov	x17, d5
 10112e4: d360fe30     	lsr	x16, x17, #32
 10112e8: 4a0e022e     	eor	w14, w17, w14
 10112ec: 4a0f01ce     	eor	w14, w14, w15
 10112f0: 4a1001ce     	eor	w14, w14, w16
 10112f4: 54fffce1     	b.ne	0x1011290 <.text+0xe0c>
 10112f8: 2a2e03ea     	mvn	w10, w14
 10112fc: 14000002     	b	0x1011304 <.text+0xe80>
 1011300: 2a1f03ea     	mov	w10, wzr
 1011304: 6b06015f     	cmp	w10, w6
 1011308: 54002321     	b.ne	0x101176c <.text+0x12e8>
 101130c: b94037ea     	ldr	w10, [sp, #0x34]
 1011310: 370807ea     	tbnz	w10, #0x1, 0x101140c <.text+0xf88>
 1011314: 34000a54     	cbz	w20, 0x101145c <.text+0xfd8>
 1011318: aa1f03ea     	mov	x10, xzr
 101131c: 14000004     	b	0x101132c <.text+0xea8>
 1011320: 9100054a     	add	x10, x10, #0x1
 1011324: eb14015f     	cmp	x10, x20
 1011328: 54000900     	b.eq	0x1011448 <.text+0xfc4>
 101132c: 386a6aed     	ldrb	w13, [x23, x10]
 1011330: b94020ae     	ldr	w14, [x5, #0x20]
 1011334: 0b0a01af     	add	w15, w13, w10
 1011338: 0b0a01ce     	add	w14, w14, w10
 101133c: 92401def     	and	x15, x15, #0xff
 1011340: 120009d0     	and	w16, w14, #0x7
 1011344: 11000dce     	add	w14, w14, #0x3
 1011348: 386f698f     	ldrb	w15, [x12, x15]
 101134c: b87058b1     	ldr	w17, [x5, w16, uxtw #2]
 1011350: 120009ce     	and	w14, w14, #0x7
 1011354: b86e58ae     	ldr	w14, [x5, w14, uxtw #2]
 1011358: 2a0f21af     	orr	w15, w13, w15, lsl #8
 101135c: 12000dad     	and	w13, w13, #0xf
 1011360: 4b0d030d     	sub	w13, w24, w13
 1011364: 4a1101ef     	eor	w15, w15, w17
 1011368: 1acd2ded     	ror	w13, w15, w13
 101136c: 528003ef     	mov	w15, #0x1f              // =31
 1011370: 6a2a01ff     	bics	wzr, w15, w10
 1011374: 0b0e01ad     	add	w13, w13, w14
 1011378: b83058ad     	str	w13, [x5, w16, uxtw #2]
 101137c: 54fffd21     	b.ne	0x1011320 <.text+0xe9c>
 1011380: 528f372f     	mov	w15, #0x79b9            // =31161
 1011384: aa0503ed     	mov	x13, x5
 1011388: 528000ae     	mov	w14, #0x5               // =5
 101138c: 72b3c6ef     	movk	w15, #0x9e37, lsl #16
 1011390: 510011d0     	sub	w16, w14, #0x4
 1011394: 924009d1     	and	x17, x14, #0x7
 1011398: b94001a0     	ldr	w0, [x13]
 101139c: 92400a10     	and	x16, x16, #0x7
 10113a0: b87178b1     	ldr	w17, [x5, x17, lsl #2]
 10113a4: 910005ce     	add	x14, x14, #0x1
 10113a8: b87078b0     	ldr	w16, [x5, x16, lsl #2]
 10113ac: f10035df     	cmp	x14, #0xd
 10113b0: 4a000226     	eor	w6, w17, w0
 10113b4: d3505e01     	ubfx	x1, x16, #16, #8
 10113b8: 92401cc6     	and	x6, x6, #0xff
 10113bc: 0b100010     	add	w16, w0, w16
 10113c0: 38666986     	ldrb	w6, [x12, x6]
 10113c4: 531b7a20     	ubfx	w0, w17, #27, #4
 10113c8: 38616981     	ldrb	w1, [x12, x1]
 10113cc: 4b0002a0     	sub	w0, w21, w0
 10113d0: 0b014210     	add	w16, w16, w1, lsl #16
 10113d4: 0b0601e1     	add	w1, w15, w6
 10113d8: 110005ef     	add	w15, w15, #0x1
 10113dc: 0b100030     	add	w16, w1, w16
 10113e0: 1ac02e10     	ror	w16, w16, w0
 10113e4: 4a110210     	eor	w16, w16, w17
 10113e8: b80045b0     	str	w16, [x13], #0x4
 10113ec: 54fffd21     	b.ne	0x1011390 <.text+0xf0c>
 10113f0: b9400cad     	ldr	w13, [x5, #0xc]
 10113f4: b94018ae     	ldr	w14, [x5, #0x18]
 10113f8: b94000af     	ldr	w15, [x5]
 10113fc: b90000ad     	str	w13, [x5]
 1011400: b9000cae     	str	w14, [x5, #0xc]
 1011404: b90018af     	str	w15, [x5, #0x18]
 1011408: 17ffffc6     	b	0x1011320 <.text+0xe9c>
 101140c: aa1f03ea     	mov	x10, xzr
 1011410: 8b0a00ad     	add	x13, x5, x10
 1011414: 9100814a     	add	x10, x10, #0x20
 1011418: 9120f1ae     	add	x14, x13, #0x83c
 101141c: 912131af     	add	x15, x13, #0x84c
 1011420: f120015f     	cmp	x10, #0x800
 1011424: 3dc001c5     	ldr	q5, [x14]
 1011428: 3dc001e6     	ldr	q6, [x15]
 101142c: 3c83c1a5     	stur	q5, [x13, #0x3c]
 1011430: 3c84c1a6     	stur	q6, [x13, #0x4c]
 1011434: 54fffee1     	b.ne	0x1011410 <.text+0xf8c>
 1011438: b94038aa     	ldr	w10, [x5, #0x38]
 101143c: b90024aa     	str	w10, [x5, #0x24]
 1011440: b94017ea     	ldr	w10, [sp, #0x14]
 1011444: 14000071     	b	0x1011608 <.text+0x1184>
 1011448: b94018aa     	ldr	w10, [x5, #0x18]
 101144c: b94030a6     	ldr	w6, [x5, #0x30]
 1011450: b90023ea     	str	w10, [sp, #0x20]
 1011454: b9401caa     	ldr	w10, [x5, #0x1c]
 1011458: b90027ea     	str	w10, [sp, #0x24]
 101145c: 294437ea     	ldp	w10, w13, [sp, #0x20]
 1011460: 528f372e     	mov	w14, #0x79b9            // =31161
 1011464: 72b3c6ee     	movk	w14, #0x9e37, lsl #16
 1011468: 4a0a00ca     	eor	w10, w6, w10
 101146c: 0b1401ad     	add	w13, w13, w20
 1011470: 290334aa     	stp	w10, w13, [x5, #0x18]
 1011474: aa0503ea     	mov	x10, x5
 1011478: 528000ad     	mov	w13, #0x5               // =5
 101147c: 510011af     	sub	w15, w13, #0x4
 1011480: 924009b0     	and	x16, x13, #0x7
 1011484: b9400151     	ldr	w17, [x10]
 1011488: 924009ef     	and	x15, x15, #0x7
 101148c: b87078b0     	ldr	w16, [x5, x16, lsl #2]
 1011490: 910005ad     	add	x13, x13, #0x1
 1011494: b86f78af     	ldr	w15, [x5, x15, lsl #2]
 1011498: f10035bf     	cmp	x13, #0xd
 101149c: 4a110201     	eor	w1, w16, w17
 10114a0: d3505de0     	ubfx	x0, x15, #16, #8
 10114a4: 92401c21     	and	x1, x1, #0xff
 10114a8: 0b0f022f     	add	w15, w17, w15
 10114ac: 38616981     	ldrb	w1, [x12, x1]
 10114b0: 531b7a11     	ubfx	w17, w16, #27, #4
 10114b4: 38606980     	ldrb	w0, [x12, x0]
 10114b8: 4b1102b1     	sub	w17, w21, w17
 10114bc: 0b0041ef     	add	w15, w15, w0, lsl #16
 10114c0: 0b0101c0     	add	w0, w14, w1
 10114c4: 110005ce     	add	w14, w14, #0x1
 10114c8: 0b0f000f     	add	w15, w0, w15
 10114cc: 1ad12def     	ror	w15, w15, w17
 10114d0: 4a1001ef     	eor	w15, w15, w16
 10114d4: b800454f     	str	w15, [x10], #0x4
 10114d8: 54fffd21     	b.ne	0x101147c <.text+0xff8>
 10114dc: b9400cad     	ldr	w13, [x5, #0xc]
 10114e0: b94018ae     	ldr	w14, [x5, #0x18]
 10114e4: aa1f03ea     	mov	x10, xzr
 10114e8: b94000af     	ldr	w15, [x5]
 10114ec: b90000ad     	str	w13, [x5]
 10114f0: b9000cae     	str	w14, [x5, #0xc]
 10114f4: b90018af     	str	w15, [x5, #0x18]
 10114f8: 1100154d     	add	w13, w10, #0x5
 10114fc: 9100054e     	add	x14, x10, #0x1
 1011500: b86a78af     	ldr	w15, [x5, x10, lsl #2]
 1011504: 924009ad     	and	x13, x13, #0x7
 1011508: 924009d0     	and	x16, x14, #0x7
 101150c: 52000141     	eor	w1, w10, #0x1
 1011510: b86d78ad     	ldr	w13, [x5, x13, lsl #2]
 1011514: b87078b0     	ldr	w16, [x5, x16, lsl #2]
 1011518: 0b010161     	add	w1, w11, w1
 101151c: f10021df     	cmp	x14, #0x8
 1011520: 4a0f01b1     	eor	w17, w13, w15
 1011524: d3505e00     	ubfx	x0, x16, #16, #8
 1011528: 0b0101ef     	add	w15, w15, w1
 101152c: 12001e31     	and	w17, w17, #0xff
 1011530: 0b1001ef     	add	w15, w15, w16
 1011534: d2400231     	eor	x17, x17, #0x1
 1011538: 38606980     	ldrb	w0, [x12, x0]
 101153c: 38716991     	ldrb	w17, [x12, x17]
 1011540: 2a004231     	orr	w17, w17, w0, lsl #16
 1011544: 531b79a0     	ubfx	w0, w13, #27, #4
 1011548: 0b1101ef     	add	w15, w15, w17
 101154c: 4b0002b0     	sub	w16, w21, w0
 1011550: 1ad02def     	ror	w15, w15, w16
 1011554: 4a0d01ed     	eor	w13, w15, w13
 1011558: b82a78ad     	str	w13, [x5, x10, lsl #2]
 101155c: aa0e03ea     	mov	x10, x14
 1011560: 54fffcc1     	b.ne	0x10114f8 <.text+0x1074>
 1011564: b9400cad     	ldr	w13, [x5, #0xc]
 1011568: b94018ae     	ldr	w14, [x5, #0x18]
 101156c: aa1f03ea     	mov	x10, xzr
 1011570: b94000af     	ldr	w15, [x5]
 1011574: b90000ad     	str	w13, [x5]
 1011578: b9000cae     	str	w14, [x5, #0xc]
 101157c: b90018af     	str	w15, [x5, #0x18]
 1011580: 1100154d     	add	w13, w10, #0x5
 1011584: 9100054e     	add	x14, x10, #0x1
 1011588: b86a78af     	ldr	w15, [x5, x10, lsl #2]
 101158c: 924009ad     	and	x13, x13, #0x7
 1011590: 924009d0     	and	x16, x14, #0x7
 1011594: 521f0141     	eor	w1, w10, #0x2
 1011598: b86d78ad     	ldr	w13, [x5, x13, lsl #2]
 101159c: b87078b0     	ldr	w16, [x5, x16, lsl #2]
 10115a0: 0b010161     	add	w1, w11, w1
 10115a4: f10021df     	cmp	x14, #0x8
 10115a8: 4a0f01b1     	eor	w17, w13, w15
 10115ac: d3505e00     	ubfx	x0, x16, #16, #8
 10115b0: 0b0101ef     	add	w15, w15, w1
 10115b4: 12001e31     	and	w17, w17, #0xff
 10115b8: 0b1001ef     	add	w15, w15, w16
 10115bc: d27f0231     	eor	x17, x17, #0x2
 10115c0: 38606980     	ldrb	w0, [x12, x0]
 10115c4: 38716991     	ldrb	w17, [x12, x17]
 10115c8: 2a004231     	orr	w17, w17, w0, lsl #16
 10115cc: 531b79a0     	ubfx	w0, w13, #27, #4
 10115d0: 0b1101ef     	add	w15, w15, w17
 10115d4: 4b0002b0     	sub	w16, w21, w0
 10115d8: 1ad02def     	ror	w15, w15, w16
 10115dc: 4a0d01ed     	eor	w13, w15, w13
 10115e0: b82a78ad     	str	w13, [x5, x10, lsl #2]
 10115e4: aa0e03ea     	mov	x10, x14
 10115e8: 54fffcc1     	b.ne	0x1011580 <.text+0x10fc>
 10115ec: b9400caa     	ldr	w10, [x5, #0xc]
 10115f0: b94018ad     	ldr	w13, [x5, #0x18]
 10115f4: b94000ae     	ldr	w14, [x5]
 10115f8: b90000aa     	str	w10, [x5]
 10115fc: b94020aa     	ldr	w10, [x5, #0x20]
 1011600: b9000cad     	str	w13, [x5, #0xc]
 1011604: b90018ae     	str	w14, [x5, #0x18]
 1011608: 1100054a     	add	w10, w10, #0x1
 101160c: b94013ef     	ldr	w15, [sp, #0x10]
 1011610: b9002cbf     	str	wzr, [x5, #0x2c]
 1011614: 3100055f     	cmn	w10, #0x1
 1011618: b90020aa     	str	w10, [x5, #0x20]
 101161c: 54000a80     	b.eq	0x101176c <.text+0x12e8>
 1011620: b9403fea     	ldr	w10, [sp, #0x3c]
 1011624: 11000673     	add	w19, w19, #0x1
 1011628: 91400bf1     	add	x17, sp, #0x2, lsl #12  // =0x2000
 101162c: 6b0f027f     	cmp	w19, w15
 1011630: 52820790     	mov	w16, #0x103c            // =4156
 1011634: 91010231     	add	x17, x17, #0x40
 1011638: 0b0a024a     	add	w10, w18, w10
 101163c: 52810872     	mov	w18, #0x843             // =2115
 1011640: 54ff9e81     	b.ne	0x1010a10 <.text+0x58c>
 1011644: 14000003     	b	0x1011650 <.text+0x11cc>
 1011648: f90017ff     	str	xzr, [sp, #0x28]
 101164c: 5280100a     	mov	w10, #0x80              // =128
 1011650: 6b03015f     	cmp	w10, w3
 1011654: 54000901     	b.ne	0x1011774 <.text+0x12f0>
 1011658: ad401504     	ldp	q4, q5, [x8]
 101165c: f0ffff68     	adrp	x8, 0x1000000
 1011660: f0ffff69     	adrp	x9, 0x1000000
 1011664: 3dc09d06     	ldr	q6, [x8, #0x270]
 1011668: f0ffff68     	adrp	x8, 0x1000000
 101166c: f0ffff6a     	adrp	x10, 0x1000000
 1011670: 3dc08d21     	ldr	q1, [x9, #0x230]
 1011674: 91400be9     	add	x9, sp, #0x2, lsl #12   // =0x2000
 1011678: 6e0440a4     	ext	v4.16b, v5.16b, v4.16b, #0x8
 101167c: 3dc05905     	ldr	q5, [x8, #0x160]
 1011680: 5282088b     	mov	w11, #0x1044            // =4164
 1011684: 91010129     	add	x9, x9, #0x40
 1011688: 3dc08942     	ldr	q2, [x10, #0x220]
 101168c: f0ffff68     	adrp	x8, 0x1000000
 1011690: 3ceb6923     	ldr	q3, [x9, x11]
 1011694: f0ffff6a     	adrp	x10, 0x1000000
 1011698: f0ffff6b     	adrp	x11, 0x1000000
 101169c: 3dc07111     	ldr	q17, [x8, #0x1c0]
 10116a0: f0ffff68     	adrp	x8, 0x1000000
 10116a4: 6ea64406     	ushl	v6.4s, v0.4s, v6.4s
 10116a8: 6ea54405     	ushl	v5.4s, v0.4s, v5.4s
 10116ac: 3dc05d47     	ldr	q7, [x10, #0x170]
 10116b0: 3dc0ad70     	ldr	q16, [x11, #0x2b0]
 10116b4: 6ea14401     	ushl	v1.4s, v0.4s, v1.4s
 10116b8: 6ea24400     	ushl	v0.4s, v0.4s, v2.4s
 10116bc: 3dc09902     	ldr	q2, [x8, #0x260]
 10116c0: 6ea74467     	ushl	v7.4s, v3.4s, v7.4s
 10116c4: 6eb04463     	ushl	v3.4s, v3.4s, v16.4s
 10116c8: 6eb14490     	ushl	v16.4s, v4.4s, v17.4s
 10116cc: 6ea24482     	ushl	v2.4s, v4.4s, v2.4s
 10116d0: 4ea61ca5     	orr	v5.16b, v5.16b, v6.16b
 10116d4: fd5033e4     	ldr	d4, [sp, #0x2060]
 10116d8: 3dc817e6     	ldr	q6, [sp, #0x2050]
 10116dc: 4ea11c00     	orr	v0.16b, v0.16b, v1.16b
 10116e0: b96067e8     	ldr	w8, [sp, #0x2064]
 10116e4: 4ea71c61     	orr	v1.16b, v3.16b, v7.16b
 10116e8: 4e040483     	dup	v3.4s, v4.s[0]
 10116ec: 3dc813e4     	ldr	q4, [sp, #0x2040]
 10116f0: 4eb01c42     	orr	v2.16b, v2.16b, v16.16b
 10116f4: 6e261ca5     	eor	v5.16b, v5.16b, v6.16b
 10116f8: 1200290a     	and	w10, w8, #0x7ff
 10116fc: 6e241c00     	eor	v0.16b, v0.16b, v4.16b
 1011700: 71017d5f     	cmp	w10, #0x5f
 1011704: 9100f129     	add	x9, x9, #0x3c
 1011708: 6e231c21     	eor	v1.16b, v1.16b, v3.16b
 101170c: 6e221ca2     	eor	v2.16b, v5.16b, v2.16b
 1011710: 6e211c00     	eor	v0.16b, v0.16b, v1.16b
 1011714: 6e231c41     	eor	v1.16b, v2.16b, v3.16b
 1011718: ad3e87a0     	stp	q0, q1, [x29, #-0x30]
 101171c: 54000343     	b.lo	0x1011784 <.text+0x1300>
 1011720: 29455ff8     	ldp	w24, w23, [sp, #0x28]
 1011724: aa0403f3     	mov	x19, x4
 1011728: 2a1f03ea     	mov	w10, wzr
 101172c: 2a1f03eb     	mov	w11, wzr
 1011730: d100c3ac     	sub	x12, x29, #0x30
 1011734: 9240290d     	and	x13, x8, #0x7ff
 1011738: 121d054e     	and	w14, w10, #0x18
 101173c: 1200096f     	and	w15, w11, #0x7
 1011740: 386d692d     	ldrb	w13, [x9, x13]
 1011744: b86f5990     	ldr	w16, [x12, w15, uxtw #2]
 1011748: 1100056b     	add	w11, w11, #0x1
 101174c: 7101017f     	cmp	w11, #0x40
 1011750: 1100214a     	add	w10, w10, #0x8
 1011754: 11007d08     	add	w8, w8, #0x1f
 1011758: 1ace21ad     	lsl	w13, w13, w14
 101175c: 4a1001ad     	eor	w13, w13, w16
 1011760: b82f598d     	str	w13, [x12, w15, uxtw #2]
 1011764: 54fffe81     	b.ne	0x1011734 <.text+0x12b0>
 1011768: 1400006b     	b	0x1011914 <.text+0x1490>
 101176c: 529c80a0     	mov	w0, #0xe405             // =58373
 1011770: 14000072     	b	0x1011938 <.text+0x14b4>
 1011774: 529c80c0     	mov	w0, #0xe406             // =58374
 1011778: 14000070     	b	0x1011938 <.text+0x14b4>
 101177c: 529c8080     	mov	w0, #0xe404             // =58372
 1011780: 1400006e     	b	0x1011938 <.text+0x14b4>
 1011784: 4f000703     	movi	v3.4s, #0x18
 1011788: 4f000604     	movi	v4.4s, #0x10
 101178c: f0ffff6a     	adrp	x10, 0x1000000
 1011790: f0ffff6b     	adrp	x11, 0x1000000
 1011794: f0ffff6c     	adrp	x12, 0x1000000
 1011798: f0ffff6d     	adrp	x13, 0x1000000
 101179c: ad7f8ba5     	ldp	q5, q2, [x29, #-0x10]
 10117a0: 3dc06140     	ldr	q0, [x10, #0x180]
 10117a4: ad7ec3b1     	ldp	q17, q16, [x29, #-0x30]
 10117a8: 3dc06561     	ldr	q1, [x11, #0x190]
 10117ac: 29455ff8     	ldp	w24, w23, [sp, #0x28]
 10117b0: 3dc07586     	ldr	q6, [x12, #0x1d0]
 10117b4: 3dc07da7     	ldr	q7, [x13, #0x1f0]
 10117b8: 2a1f03ea     	mov	w10, wzr
 10117bc: 0b0a010b     	add	w11, w8, w10
 10117c0: 4f235436     	shl	v22.4s, v1.4s, #0x3
 10117c4: 4f235417     	shl	v23.4s, v0.4s, #0x3
 10117c8: 1101756e     	add	w14, w11, #0x5d
 10117cc: 1101f16f     	add	w15, w11, #0x7c
 10117d0: 1102e971     	add	w17, w11, #0xba
 10117d4: 1103e160     	add	w0, w11, #0xf8
 10117d8: 1104d962     	add	w2, w11, #0x136
 10117dc: 1105d165     	add	w5, w11, #0x174
 10117e0: 11007d6c     	add	w12, w11, #0x1f
 10117e4: 1100f96d     	add	w13, w11, #0x3e
 10117e8: 11026d70     	add	w16, w11, #0x9b
 10117ec: 11036572     	add	w18, w11, #0xd9
 10117f0: 11045d61     	add	w1, w11, #0x117
 10117f4: 11055563     	add	w3, w11, #0x155
 10117f8: 11064d66     	add	w6, w11, #0x193
 10117fc: 1106c967     	add	w7, w11, #0x1b2
 1011800: 11074573     	add	w19, w11, #0x1d1
 1011804: 92402974     	and	x20, x11, #0x7ff
 1011808: 924029d6     	and	x22, x14, #0x7ff
 101180c: 924029eb     	and	x11, x15, #0x7ff
 1011810: 92402a2e     	and	x14, x17, #0x7ff
 1011814: 92402811     	and	x17, x0, #0x7ff
 1011818: 92402840     	and	x0, x2, #0x7ff
 101181c: 924028a2     	and	x2, x5, #0x7ff
 1011820: 92402995     	and	x21, x12, #0x7ff
 1011824: 92402a0f     	and	x15, x16, #0x7ff
 1011828: 92402a50     	and	x16, x18, #0x7ff
 101182c: 92402832     	and	x18, x1, #0x7ff
 1011830: 92402861     	and	x1, x3, #0x7ff
 1011834: 924028c3     	and	x3, x6, #0x7ff
 1011838: 3c746932     	ldr	b18, [x9, x20]
 101183c: 3c626933     	ldr	b19, [x9, x2]
 1011840: 3c716934     	ldr	b20, [x9, x17]
 1011844: 3c6b6935     	ldr	b21, [x9, x11]
 1011848: 8b150126     	add	x6, x9, x21
 101184c: 8b0f012f     	add	x15, x9, x15
 1011850: 8b120131     	add	x17, x9, x18
 1011854: 8b030132     	add	x18, x9, x3
 1011858: 0d4010d2     	ld1	{ v18.b }[4], [x6]
 101185c: 0d401253     	ld1	{ v19.b }[4], [x18]
 1011860: 0d401234     	ld1	{ v20.b }[4], [x17]
 1011864: 0d4011f5     	ld1	{ v21.b }[4], [x15]
 1011868: 924029ad     	and	x13, x13, #0x7ff
 101186c: 924028e5     	and	x5, x7, #0x7ff
 1011870: 8b0d0127     	add	x7, x9, x13
 1011874: 8b0e012b     	add	x11, x9, x14
 1011878: 8b10012e     	add	x14, x9, x16
 101187c: 8b000130     	add	x16, x9, x0
 1011880: 8b050132     	add	x18, x9, x5
 1011884: 4d4000f2     	ld1	{ v18.b }[8], [x7]
 1011888: 4d400253     	ld1	{ v19.b }[8], [x18]
 101188c: 4d400214     	ld1	{ v20.b }[8], [x16]
 1011890: 4f2354f8     	shl	v24.4s, v7.4s, #0x3
 1011894: 4d400175     	ld1	{ v21.b }[8], [x11]
 1011898: 4f2354d9     	shl	v25.4s, v6.4s, #0x3
 101189c: 92402a6c     	and	x12, x19, #0x7ff
 10118a0: 8b16012d     	add	x13, x9, x22
 10118a4: 8b010131     	add	x17, x9, x1
 10118a8: 8b0c012c     	add	x12, x9, x12
 10118ac: 4d4011b2     	ld1	{ v18.b }[12], [x13]
 10118b0: 4d401193     	ld1	{ v19.b }[12], [x12]
 10118b4: 4d401234     	ld1	{ v20.b }[12], [x17]
 10118b8: 4e231f18     	and	v24.16b, v24.16b, v3.16b
 10118bc: 4e231ef7     	and	v23.16b, v23.16b, v3.16b
 10118c0: 4e231ed6     	and	v22.16b, v22.16b, v3.16b
 10118c4: 4d4011d5     	ld1	{ v21.b }[12], [x14]
 10118c8: 4e231f39     	and	v25.16b, v25.16b, v3.16b
 10118cc: 4ea484e7     	add	v7.4s, v7.4s, v4.4s
 10118d0: 4ea484c6     	add	v6.4s, v6.4s, v4.4s
 10118d4: 4ea48421     	add	v1.4s, v1.4s, v4.4s
 10118d8: 4ea48400     	add	v0.4s, v0.4s, v4.4s
 10118dc: 6eb64694     	ushl	v20.4s, v20.4s, v22.4s
 10118e0: 6eb74673     	ushl	v19.4s, v19.4s, v23.4s
 10118e4: 6eb84652     	ushl	v18.4s, v18.4s, v24.4s
 10118e8: 6eb946b5     	ushl	v21.4s, v21.4s, v25.4s
 10118ec: 1107c14a     	add	w10, w10, #0x1f0
 10118f0: 711f015f     	cmp	w10, #0x7c0
 10118f4: 6e311e51     	eor	v17.16b, v18.16b, v17.16b
 10118f8: 6e221e62     	eor	v2.16b, v19.16b, v2.16b
 10118fc: 6e251e85     	eor	v5.16b, v20.16b, v5.16b
 1011900: 6e301eb0     	eor	v16.16b, v21.16b, v16.16b
 1011904: 54fff5c1     	b.ne	0x10117bc <.text+0x1338>
 1011908: aa0403f3     	mov	x19, x4
 101190c: ad3ec3b1     	stp	q17, q16, [x29, #-0x30]
 1011910: ad3f8ba5     	stp	q5, q2, [x29, #-0x10]
 1011914: d100c3a0     	sub	x0, x29, #0x30
 1011918: 52800201     	mov	w1, #0x10               // =16
 101191c: 94000010     	bl	0x101195c <.text+0x14d8>
 1011920: ad7e87a0     	ldp	q0, q1, [x29, #-0x30]
 1011924: 52800500     	mov	w0, #0x28               // =40
 1011928: 29045e78     	stp	w24, w23, [x19, #0x20]
 101192c: ad000660     	stp	q0, q1, [x19]
 1011930: 14000002     	b	0x1011938 <.text+0x14b4>
 1011934: 529c8060     	mov	w0, #0xe403             // =58371
 1011938: 914013ff     	add	sp, sp, #0x4, lsl #12   // =0x4000
 101193c: 9103c3ff     	add	sp, sp, #0xf0
 1011940: a9454ff4     	ldp	x20, x19, [sp, #0x50]
 1011944: a94457f6     	ldp	x22, x21, [sp, #0x40]
 1011948: a9435ff8     	ldp	x24, x23, [sp, #0x30]
 101194c: a94267fa     	ldp	x26, x25, [sp, #0x20]
 1011950: a9416ffc     	ldp	x28, x27, [sp, #0x10]
 1011954: a8c67bfd     	ldp	x29, x30, [sp], #0x60
 1011958: d65f03c0     	ret
 101195c: 528f372a     	mov	w10, #0x79b9            // =31161
 1011960: 2a1f03e8     	mov	w8, wzr
 1011964: d503201f     	nop
 1011968: 10f74b09     	adr	x9, 0x10002c8
 101196c: 72b3c6ea     	movk	w10, #0x9e37, lsl #16
 1011970: 1280008b     	mov	w11, #-0x5              // =-5
 1011974: aa1f03ec     	mov	x12, xzr
 1011978: 9100058d     	add	x13, x12, #0x1
 101197c: 1100158e     	add	w14, w12, #0x5
 1011980: b86c780f     	ldr	w15, [x0, x12, lsl #2]
 1011984: 924009b0     	and	x16, x13, #0x7
 1011988: 924009ce     	and	x14, x14, #0x7
 101198c: 4a0c0102     	eor	w2, w8, w12
 1011990: b8707810     	ldr	w16, [x0, x16, lsl #2]
 1011994: b86e780e     	ldr	w14, [x0, x14, lsl #2]
 1011998: 4a0801f1     	eor	w17, w15, w8
 101199c: 0b0f004f     	add	w15, w2, w15
 10119a0: f10021bf     	cmp	x13, #0x8
 10119a4: 4a0e0231     	eor	w17, w17, w14
 10119a8: d3505e12     	ubfx	x18, x16, #16, #8
 10119ac: 0b1001ef     	add	w15, w15, w16
 10119b0: 92401e31     	and	x17, x17, #0xff
 10119b4: 531b79d0     	ubfx	w16, w14, #27, #4
 10119b8: 0b0a01ef     	add	w15, w15, w10
 10119bc: 38716931     	ldrb	w17, [x9, x17]
 10119c0: 38726932     	ldrb	w18, [x9, x18]
 10119c4: 4b100170     	sub	w16, w11, w16
 10119c8: 2a124231     	orr	w17, w17, w18, lsl #16
 10119cc: 0b1101ef     	add	w15, w15, w17
 10119d0: 1ad02def     	ror	w15, w15, w16
 10119d4: 4a0e01ee     	eor	w14, w15, w14
 10119d8: b82c780e     	str	w14, [x0, x12, lsl #2]
 10119dc: aa0d03ec     	mov	x12, x13
 10119e0: 54fffcc1     	b.ne	0x1011978 <.text+0x14f4>
 10119e4: b9400c0c     	ldr	w12, [x0, #0xc]
 10119e8: b940180d     	ldr	w13, [x0, #0x18]
 10119ec: 11000508     	add	w8, w8, #0x1
 10119f0: b940000e     	ldr	w14, [x0]
 10119f4: 6b01011f     	cmp	w8, w1
 10119f8: b900000c     	str	w12, [x0]
 10119fc: b9000c0d     	str	w13, [x0, #0xc]
 1011a00: b900180e     	str	w14, [x0, #0x18]
 1011a04: 54fffb81     	b.ne	0x1011974 <.text+0x14f0>
 1011a08: d65f03c0     	ret
