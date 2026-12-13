
.tmp/apk/assets/dsp_handler.bin:	file format elf64-littleaarch64

Disassembly of section .text:

0000000001010484 <.text>:
 1010484:      	cmp	w0, #0xc7
 1010488:      	b.eq	0x10108e8 <.text+0x464>
 101048c:      	cmp	w0, #0xb4
 1010490:      	b.eq	0x10105b0 <.text+0x12c>
 1010494:      	cmp	w0, #0x93
 1010498:      	b.ne	0x1010990 <.text+0x50c>
 101049c:      	cmp	w3, #0x8
 10104a0:      	b.ne	0x10109a8 <.text+0x524>
 10104a4:      	ldp	w8, w9, [x2]
 10104a8:      	mov	w11, #0x1085            // =4229
 10104ac:      	mov	w18, #0xf0f1            // =61681
 10104b0:      	movk	w11, #0x842, lsl #16
 10104b4:      	movk	w18, #0xf0f0, lsl #16
 10104b8:      	add	w10, w8, w8, lsl #1
 10104bc:      	lsl	w16, w8, #3
 10104c0:      	tst	w8, #0x1
 10104c4:      	add	w13, w10, #0x5
 10104c8:      	sub	w16, w16, w8
 10104cc:      	umull	x10, w13, w11
 10104d0:      	ldp	w15, w11, [x1]
 10104d4:      	umull	x18, w16, w18
 10104d8:      	lsr	x14, x10, #32
 10104dc:      	ldp	w12, w10, [x1, #0x8]
 10104e0:      	sub	w17, w13, w14
 10104e4:      	eor	w0, w9, w15, lsl #11
 10104e8:      	lsr	x18, x18, #36
 10104ec:      	add	w14, w14, w17, lsr #1
 10104f0:      	mov	w17, #0x4925            // =18725
 10104f4:      	movk	w17, #0x2492, lsl #16
 10104f8:      	eor	w15, w0, w15
 10104fc:      	eor	w0, w11, w10
 1010500:      	add	w13, w13, w14, lsr #4
 1010504:      	lsr	w14, w10, #19
 1010508:      	umull	x17, w8, w17
 101050c:      	eor	w9, w9, w12
 1010510:      	stp	w11, w12, [x1]
 1010514:      	mov	w11, #0xa73d            // =42813
 1010518:      	eor	w14, w14, w15, lsr #8
 101051c:      	mvn	w13, w13
 1010520:      	eor	w15, w10, w15
 1010524:      	ror	w13, w0, w13
 1010528:      	lsr	x17, x17, #32
 101052c:      	mov	w0, #0x8                // =8
 1010530:      	eor	w14, w14, w15
 1010534:      	add	w15, w18, w18, lsl #4
 1010538:      	eor	w13, w13, w14, ror #25
 101053c:      	sub	w18, w8, w17
 1010540:      	stp	w10, w14, [x1, #0x8]
 1010544:      	add	w17, w17, w18, lsr #1
 1010548:      	sub	w15, w16, w15
 101054c:      	mov	w10, #0x41              // =65
 1010550:      	eor	w9, w13, w9
 1010554:      	mov	w13, #0x9e37            // =40503
 1010558:      	sturh	w0, [x4, #0x1]
 101055c:      	lsr	w9, w9, w15
 1010560:      	lsr	w15, w17, #2
 1010564:      	strb	w10, [x4, #0x3]
 1010568:      	mul	w9, w9, w13
 101056c:      	mov	w13, #0x6d2b            // =27947
 1010570:      	sub	w15, w15, w15, lsl #3
 1010574:      	madd	w9, w8, w13, w9
 1010578:      	mov	w13, #0x1f3d            // =7997
 101057c:      	add	w15, w8, w15
 1010580:      	add	w9, w9, w13
 1010584:      	add	w13, w15, #0x1
 1010588:      	eor	w15, w15, #0xf
 101058c:      	lsl	w13, w9, w13
 1010590:      	and	w9, w9, #0xffff
 1010594:      	lsr	w9, w9, w15
 1010598:      	and	w12, w13, #0xfffe
 101059c:      	ubfiz	w13, w8, #2, #1
 10105a0:      	orr	w9, w12, w9
 10105a4:      	eor	w9, w9, w11
 10105a8:      	strb	w13, [x4]
 10105ac:      	b	0x1010974 <.text+0x4f0>
 10105b0:      	cmp	w3, #0x80
 10105b4:      	b.lo	0x1010998 <.text+0x514>
 10105b8:      	ldr	w8, [x2]
 10105bc:      	mov	w9, #0x4944             // =18756
 10105c0:      	movk	w9, #0x4c41, lsl #16
 10105c4:      	cmp	w8, w9
 10105c8:      	b.ne	0x1010998 <.text+0x514>
 10105cc:      	ldr	w8, [x2, #0x4]
 10105d0:      	sub	w8, w8, #0x344, lsl #12 // =0x344000
 10105d4:      	cmp	w8, #0xb42
 10105d8:      	b.ne	0x1010998 <.text+0x514>
 10105dc:      	stp	x29, x30, [sp, #-0x60]!
 10105e0:      	stp	x28, x27, [sp, #0x10]
 10105e4:      	stp	x26, x25, [sp, #0x20]
 10105e8:      	stp	x24, x23, [sp, #0x30]
 10105ec:      	stp	x22, x21, [sp, #0x40]
 10105f0:      	stp	x20, x19, [sp, #0x50]
 10105f4:      	mov	x29, sp
 10105f8:      	sub	sp, sp, #0x4, lsl #12   // =0x4000
 10105fc:      	sub	sp, sp, #0xf0
 1010600:      	adrp	x8, 0x1000000
 1010604:      	adrp	x9, 0x1000000
 1010608:      	ldr	q0, [x1]
 101060c:      	ldr	q1, [x8, #0x240]
 1010610:      	ldr	q2, [x9, #0x2a0]
 1010614:      	adrp	x8, 0x1000000
 1010618:      	adrp	x9, 0x1000000
 101061c:      	ldr	q3, [x8, #0x1a0]
 1010620:      	adrp	x8, 0x1000000
 1010624:      	ldr	q4, [x9, #0x1b0]
 1010628:      	ushl	v1.4s, v0.4s, v1.4s
 101062c:      	ushl	v2.4s, v0.4s, v2.4s
 1010630:      	ushl	v3.4s, v0.4s, v3.4s
 1010634:      	adrp	x9, 0x1000000
 1010638:      	add	x27, sp, #0x1, lsl #12  // =0x1000
 101063c:      	ushl	v4.4s, v0.4s, v4.4s
 1010640:      	mov	w12, #0x103c            // =4156
 1010644:      	mov	w11, #0x79b9            // =31161
 1010648:      	orr	v1.16b, v2.16b, v1.16b
 101064c:      	add	x14, sp, #0x2, lsl #12  // =0x2000
 1010650:      	mov	w13, wzr
 1010654:      	add	x27, x27, #0x40
 1010658:      	movk	w11, #0x9e37, lsl #16
 101065c:      	add	x14, x14, #0x40
 1010660:      	orr	v2.16b, v4.16b, v3.16b
 1010664:      	ldp	q3, q4, [x2, #0x10]
 1010668:      	mov	w15, #-0x5              // =-5
 101066c:      	str	xzr, [sp, #0x2068]
 1010670:      	str	xzr, [sp, #0x2060]
 1010674:      	eor	v1.16b, v3.16b, v1.16b
 1010678:      	eor	v2.16b, v2.16b, v4.16b
 101067c:      	ldr	q3, [x8, #0x250]
 1010680:      	ldr	q4, [x9, #0x200]
 1010684:      	add	x8, sp, #0x2, lsl #12   // =0x2000
 1010688:      	sub	x9, x29, #0x30
 101068c:      	add	x8, x8, #0x40
 1010690:      	eor	v3.16b, v1.16b, v3.16b
 1010694:      	eor	v4.16b, v2.16b, v4.16b
 1010698:      	add	x10, x8, #0x1, lsl #12  // =0x1000
 101069c:      	add	x8, x8, x12
 10106a0:      	nop
 10106a4:      	adr	x12, 0x10002c8
 10106a8:      	str	q3, [sp, #0x2040]
 10106ac:      	str	q4, [sp, #0x2050]
 10106b0:      	mov	x16, xzr
 10106b4:      	add	x17, x16, #0x1
 10106b8:      	add	w18, w16, #0x5
 10106bc:      	ldr	w0, [x14, x16, lsl #2]
 10106c0:      	and	x1, x17, #0x7
 10106c4:      	and	x18, x18, #0x7
 10106c8:      	eor	w7, w13, w16
 10106cc:      	ldr	w1, [x14, x1, lsl #2]
 10106d0:      	ldr	w18, [x14, x18, lsl #2]
 10106d4:      	eor	w5, w0, w13
 10106d8:      	add	w7, w11, w7
 10106dc:      	cmp	x17, #0x8
 10106e0:      	eor	w5, w5, w18
 10106e4:      	ubfx	x6, x1, #16, #8
 10106e8:      	add	w0, w0, w7
 10106ec:      	and	x5, x5, #0xff
 10106f0:      	add	w0, w0, w1
 10106f4:      	ldrb	w5, [x12, x5]
 10106f8:      	ldrb	w6, [x12, x6]
 10106fc:      	orr	w5, w5, w6, lsl #16
 1010700:      	ubfx	w6, w18, #27, #4
 1010704:      	add	w0, w0, w5
 1010708:      	sub	w1, w15, w6
 101070c:      	ror	w0, w0, w1
 1010710:      	eor	w18, w0, w18
 1010714:      	str	w18, [x14, x16, lsl #2]
 1010718:      	mov	x16, x17
 101071c:      	b.ne	0x10106b4 <.text+0x230>
 1010720:      	ldr	w16, [sp, #0x204c]
 1010724:      	ldr	w17, [sp, #0x2058]
 1010728:      	add	w13, w13, #0x1
 101072c:      	ldr	w18, [sp, #0x2040]
 1010730:      	cmp	w13, #0xc
 1010734:      	str	w16, [sp, #0x2040]
 1010738:      	str	w17, [sp, #0x204c]
 101073c:      	str	w18, [sp, #0x2058]
 1010740:      	b.ne	0x10106b0 <.text+0x22c>
 1010744:      	add	x16, sp, #0x2, lsl #12  // =0x2000
 1010748:      	mov	w13, wzr
 101074c:      	mov	w14, wzr
 1010750:      	mov	x15, xzr
 1010754:      	add	x16, x16, #0x40
 1010758:      	and	x17, x15, #0x7
 101075c:      	lsr	w18, w15, #8
 1010760:      	and	w0, w14, #0x18
 1010764:      	ldr	w17, [x16, x17, lsl #2]
 1010768:      	add	w14, w14, #0x8
 101076c:      	ldr	w18, [x16, x18, lsl #2]
 1010770:      	add	w17, w13, w17
 1010774:      	add	w13, w13, #0x7
 1010778:      	and	x17, x17, #0xff
 101077c:      	lsr	w18, w18, w0
 1010780:      	add	x0, x16, x15
 1010784:      	ldrb	w17, [x12, x17]
 1010788:      	add	x15, x15, #0x1
 101078c:      	cmp	x15, #0x800
 1010790:      	eor	w17, w17, w18
 1010794:      	strb	w17, [x0, #0x3c]
 1010798:      	b.ne	0x1010758 <.text+0x2d4>
 101079c:      	adrp	x14, 0x1000000
 10107a0:      	str	wzr, [x10, #0x68]
 10107a4:      	mov	w13, wzr
 10107a8:      	ldr	q3, [x14, #0x210]
 10107ac:      	adrp	x14, 0x1000000
 10107b0:      	str	xzr, [x10, #0x60]
 10107b4:      	ldr	q4, [x14, #0x280]
 10107b8:      	str	wzr, [x10, #0x5c]
 10107bc:      	mov	w14, #-0x5              // =-5
 10107c0:      	eor	v1.16b, v1.16b, v3.16b
 10107c4:      	str	wzr, [sp, #0x2064]
 10107c8:      	eor	v2.16b, v2.16b, v4.16b
 10107cc:      	stur	q1, [x10, #0x3c]
 10107d0:      	stur	q2, [x10, #0x4c]
 10107d4:      	add	x10, sp, #0x2, lsl #12  // =0x2000
 10107d8:      	add	x10, x10, #0x40
 10107dc:      	mov	w15, #0x40f             // =1039
 10107e0:      	sub	w16, w15, #0x40e
 10107e4:      	sub	w17, w15, #0x40a
 10107e8:      	ldr	w18, [x10, x15, lsl #2]
 10107ec:      	and	x16, x16, #0x7
 10107f0:      	and	x17, x17, #0x7
 10107f4:      	sub	w5, w15, #0x40f
 10107f8:      	ldr	w16, [x8, x16, lsl #2]
 10107fc:      	ldr	w17, [x8, x17, lsl #2]
 1010800:      	eor	w0, w18, w13
 1010804:      	eor	w5, w13, w5
 1010808:      	eor	w0, w0, w17
 101080c:      	ubfx	x1, x16, #16, #8
 1010810:      	add	w5, w11, w5
 1010814:      	and	x0, x0, #0xff
 1010818:      	add	w18, w18, w5
 101081c:      	ldrb	w0, [x12, x0]
 1010820:      	ldrb	w1, [x12, x1]
 1010824:      	add	w16, w18, w16
 1010828:      	orr	w0, w0, w1, lsl #16
 101082c:      	ubfx	w1, w17, #27, #4
 1010830:      	add	w16, w16, w0
 1010834:      	sub	w18, w14, w1
 1010838:      	ror	w16, w16, w18
 101083c:      	eor	w16, w16, w17
 1010840:      	str	w16, [x10, x15, lsl #2]
 1010844:      	add	x15, x15, #0x1
 1010848:      	cmp	x15, #0x417
 101084c:      	b.ne	0x10107e0 <.text+0x35c>
 1010850:      	ldr	w15, [sp, #0x3088]
 1010854:      	ldr	w16, [sp, #0x3094]
 1010858:      	add	w13, w13, #0x1
 101085c:      	ldr	w17, [sp, #0x307c]
 1010860:      	cmp	w13, #0xc
 1010864:      	str	w15, [sp, #0x307c]
 1010868:      	str	w16, [sp, #0x3088]
 101086c:      	str	w17, [sp, #0x3094]
 1010870:      	b.ne	0x10107dc <.text+0x358>
 1010874:      	add	x16, sp, #0x2, lsl #12  // =0x2000
 1010878:      	mov	w15, #0x1078            // =4216
 101087c:      	mov	w10, wzr
 1010880:      	add	x16, x16, #0x40
 1010884:      	mov	w13, wzr
 1010888:      	mov	x14, xzr
 101088c:      	add	x15, x16, x15
 1010890:      	and	x16, x14, #0x7
 1010894:      	lsr	w17, w14, #8
 1010898:      	and	w18, w13, #0x18
 101089c:      	ldr	w16, [x8, x16, lsl #2]
 10108a0:      	add	w13, w13, #0x8
 10108a4:      	ldr	w17, [x8, x17, lsl #2]
 10108a8:      	add	w16, w10, w16
 10108ac:      	add	w10, w10, #0x7
 10108b0:      	and	x16, x16, #0xff
 10108b4:      	lsr	w17, w17, w18
 10108b8:      	ldrb	w16, [x12, x16]
 10108bc:      	eor	w16, w16, w17
 10108c0:      	strb	w16, [x15, x14]
 10108c4:      	add	x14, x14, #0x1
 10108c8:      	cmp	x14, #0x800
 10108cc:      	b.ne	0x1010890 <.text+0x40c>
 10108d0:      	ldr	w15, [x2, #0x8]
 10108d4:      	str	wzr, [sp, #0x30a0]
 10108d8:      	cmp	w15, #0x10
 10108dc:      	b.ls	0x10109b0 <.text+0x52c>
 10108e0:      	mov	w0, #0xe402             // =58370
 10108e4:      	b	0x1011938 <.text+0x14b4>
 10108e8:      	cmp	w3, #0x8
 10108ec:      	b.ne	0x10109a0 <.text+0x51c>
 10108f0:      	ldr	w8, [x2]
 10108f4:      	mov	w9, #0x4925             // =18725
 10108f8:      	mov	w10, #0x41              // =65
 10108fc:      	movk	w9, #0x2492, lsl #16
 1010900:      	mov	w0, #0x8                // =8
 1010904:      	strb	w10, [x4, #0x3]
 1010908:      	umull	x9, w8, w9
 101090c:      	ubfiz	w11, w8, #2, #1
 1010910:      	sturh	w0, [x4, #0x1]
 1010914:      	mov	w12, #0x6d2b            // =27947
 1010918:      	tst	w8, #0x1
 101091c:      	strb	w11, [x4]
 1010920:      	mov	w11, #0x9e37            // =40503
 1010924:      	lsr	x9, x9, #32
 1010928:      	sub	w10, w8, w9
 101092c:      	add	w9, w9, w10, lsr #1
 1010930:      	ldr	w10, [x2, #0x4]
 1010934:      	lsr	w9, w9, #2
 1010938:      	mul	w10, w10, w11
 101093c:      	mov	w11, #0x1f3d            // =7997
 1010940:      	madd	w10, w8, w12, w10
 1010944:      	sub	w9, w9, w9, lsl #3
 1010948:      	add	w9, w8, w9
 101094c:      	add	w10, w10, w11
 1010950:      	add	w11, w9, #0x1
 1010954:      	and	w12, w10, #0xffff
 1010958:      	eor	w9, w9, #0xf
 101095c:      	lsl	w10, w10, w11
 1010960:      	lsr	w9, w12, w9
 1010964:      	mov	w11, #0xa73d            // =42813
 1010968:      	and	w10, w10, #0xfffe
 101096c:      	orr	w9, w10, w9
 1010970:      	eor	w9, w9, w11
 1010974:      	rev16	w8, w9
 1010978:      	csel	w8, w9, w8, eq
 101097c:      	lsr	w9, w8, #8
 1010980:      	strb	w8, [x4, #0x4]
 1010984:      	strh	wzr, [x4, #0x6]
 1010988:      	strb	w9, [x4, #0x5]
 101098c:      	ret
 1010990:      	mov	w0, #-0x1               // =-1
 1010994:      	ret
 1010998:      	mov	w0, #0xe401             // =58369
 101099c:      	ret
 10109a0:      	mov	w0, #0xe412             // =58386
 10109a4:      	ret
 10109a8:      	mov	w0, #0xe411             // =58385
 10109ac:      	ret
 10109b0:      	cbz	w15, 0x1011648 <.text+0x11c4>
 10109b4:      	adrp	x13, 0x1000000
 10109b8:      	adrp	x14, 0x1000000
 10109bc:      	add	x17, sp, #0x2, lsl #12  // =0x2000
 10109c0:      	ldr	q1, [x13, #0x2b0]
 10109c4:      	ldr	d2, [x14, #0x2c0]
 10109c8:      	adrp	x13, 0x1000000
 10109cc:      	adrp	x14, 0x1000000
 10109d0:      	add	x22, sp, #0x1, lsl #12  // =0x1000
 10109d4:      	mov	w26, #0x8320            // =33568
 10109d8:      	ldr	q3, [x13, #0x290]
 10109dc:      	ldr	q4, [x14, #0x1e0]
 10109e0:      	mov	w19, wzr
 10109e4:      	mov	w10, #0x80              // =128
 10109e8:      	mov	w16, #0x103c            // =4156
 10109ec:      	add	x17, x17, #0x40
 10109f0:      	mov	w18, #0x843             // =2115
 10109f4:      	sub	x7, x29, #0x30
 10109f8:      	mov	w21, #-0x5              // =-5
 10109fc:      	add	x22, x22, #0x40
 1010a00:      	add	x23, sp, #0x40
 1010a04:      	movk	w26, #0xedb8, lsl #16
 1010a08:      	str	xzr, [sp, #0x28]
 1010a0c:      	str	w15, [sp, #0x10]
 1010a10:      	add	w14, w10, #0x8
 1010a14:      	add	w13, w10, #0x8
 1010a18:      	str	w13, [sp, #0x3c]
 1010a1c:      	subs	w13, w3, w14
 1010a20:      	b.lo	0x1011934 <.text+0x14b0>
 1010a24:      	add	x14, x2, w10, uxtw
 1010a28:      	ldrb	w0, [x14]
 1010a2c:      	and	w10, w0, #0xff
 1010a30:      	cmp	w10, #0x1
 1010a34:      	b.hi	0x1011934 <.text+0x14b0>
 1010a38:      	and	x10, x0, #0xff
 1010a3c:      	umaddl	x5, w10, w16, x17
 1010a40:      	ldr	w10, [x5, #0x2c]
 1010a44:      	cbnz	w10, 0x101177c <.text+0x12f8>
 1010a48:      	str	w19, [sp, #0x38]
 1010a4c:      	ldrb	w19, [x14, #0x2]
 1010a50:      	ldrb	w10, [x14, #0x3]
 1010a54:      	orr	w17, w19, w10, lsl #8
 1010a58:      	ldr	w10, [x5, #0x20]
 1010a5c:      	cmp	w17, w10
 1010a60:      	b.ne	0x101177c <.text+0x12f8>
 1010a64:      	mul	w10, w17, w18
 1010a68:      	add	w16, w19, #0x3
 1010a6c:      	str	x0, [sp, #0x18]
 1010a70:      	and	x16, x16, #0x7
 1010a74:      	lsr	w10, w10, #16
 1010a78:      	sub	w15, w17, w10
 1010a7c:      	and	w15, w15, #0xfffe
 1010a80:      	add	w10, w10, w15, lsr #1
 1010a84:      	and	x15, x19, #0x7
 1010a88:      	ldr	w0, [x5, x15, lsl #2]
 1010a8c:      	ldr	w15, [x5, x16, lsl #2]
 1010a90:      	add	w10, w17, w10, lsr #4
 1010a94:      	eor	w15, w15, w0
 1010a98:      	mvn	w10, w10
 1010a9c:      	ror	w10, w15, w10
 1010aa0:      	ldr	w15, [x14, #0x4]
 1010aa4:      	eor	w10, w10, w15
 1010aa8:      	mov	w15, #0x79f3            // =31219
 1010aac:      	movk	w15, #0x6d2b, lsl #16
 1010ab0:      	add	w15, w15, #0x2
 1010ab4:      	eor	w18, w10, w15
 1010ab8:      	mov	w15, #-0x1001           // =-4097
 1010abc:      	add	w15, w18, w15
 1010ac0:      	cmn	w15, #0xffb
 1010ac4:      	b.lo	0x101177c <.text+0x12f8>
 1010ac8:      	ldrb	w25, [x14, #0x1]
 1010acc:      	str	w25, [x5, #0x28]
 1010ad0:      	tbz	w25, #0x1, 0x1010b08 <.text+0x684>
 1010ad4:      	mov	x14, xzr
 1010ad8:      	add	x15, x5, x14
 1010adc:      	add	x14, x14, #0x20
 1010ae0:      	ldur	q5, [x15, #0x3c]
 1010ae4:      	ldur	q6, [x15, #0x4c]
 1010ae8:      	add	x16, x15, #0x83c
 1010aec:      	add	x15, x15, #0x84c
 1010af0:      	cmp	x14, #0x800
 1010af4:      	str	q5, [x16]
 1010af8:      	str	q6, [x15]
 1010afc:      	b.ne	0x1010ad8 <.text+0x654>
 1010b00:      	ldr	w14, [x5, #0x24]
 1010b04:      	str	w14, [x5, #0x38]
 1010b08:      	tbz	w25, #0x0, 0x1010b68 <.text+0x6e4>
 1010b0c:      	mov	w1, w17
 1010b10:      	mov	w14, wzr
 1010b14:      	mov	w15, wzr
 1010b18:      	mov	x16, xzr
 1010b1c:      	add	x6, x5, #0x3c
 1010b20:      	and	x17, x16, #0x7
 1010b24:      	lsr	w20, w16, #8
 1010b28:      	and	w24, w15, #0x18
 1010b2c:      	ldr	w17, [x5, x17, lsl #2]
 1010b30:      	add	w15, w15, #0x8
 1010b34:      	ldr	w20, [x5, x20, lsl #2]
 1010b38:      	add	w17, w14, w17
 1010b3c:      	add	w14, w14, #0x7
 1010b40:      	and	x17, x17, #0xff
 1010b44:      	lsr	w20, w20, w24
 1010b48:      	ldrb	w17, [x12, x17]
 1010b4c:      	eor	w17, w17, w20
 1010b50:      	strb	w17, [x6, x16]
 1010b54:      	add	x16, x16, #0x1
 1010b58:      	cmp	x16, #0x800
 1010b5c:      	b.ne	0x1010b20 <.text+0x69c>
 1010b60:      	mov	w17, w1
 1010b64:      	str	wzr, [x5, #0x24]
 1010b68:      	cmp	w18, w13
 1010b6c:      	mov	w13, #0x1               // =1
 1010b70:      	str	w13, [x5, #0x2c]
 1010b74:      	b.hi	0x101177c <.text+0x12f8>
 1010b78:      	mov	w13, #0x9f3b            // =40763
 1010b7c:      	ldr	w24, [x5]
 1010b80:      	ldr	w16, [x5, #0x1c]
 1010b84:      	movk	w13, #0x45d, lsl #16
 1010b88:      	ldur	q7, [x5, #0x4]
 1010b8c:      	ldur	d16, [x5, #0x14]
 1010b90:      	madd	w13, w17, w13, w18
 1010b94:      	mov	x15, xzr
 1010b98:      	str	w25, [sp, #0x34]
 1010b9c:      	str	w17, [sp, #0x14]
 1010ba0:      	dup	v5.4s, w13
 1010ba4:      	eor	w14, w24, w13
 1010ba8:      	add	w13, w13, #0x7
 1010bac:      	eor	w13, w16, w13
 1010bb0:      	str	w14, [x27, #0x3080]
 1010bb4:      	str	w13, [x9, #0x1c]
 1010bb8:      	ldr	w13, [x5, #0x18]
 1010bbc:      	add	v6.4s, v5.4s, v1.4s
 1010bc0:      	add	v5.2s, v5.2s, v2.2s
 1010bc4:      	stp	w13, w16, [sp, #0x20]
 1010bc8:      	ldr	w13, [sp, #0x3c]
 1010bcc:      	eor	v6.16b, v7.16b, v6.16b
 1010bd0:      	eor	v5.8b, v16.8b, v5.8b
 1010bd4:      	add	x14, x2, w13, uxtw
 1010bd8:      	stur	q6, [x9, #0x4]
 1010bdc:      	stur	d5, [x9, #0x14]
 1010be0:      	b	0x1010c4c <.text+0x7c8>
 1010be4:      	add	w13, w15, #0x3
 1010be8:      	and	x16, x15, #0x7
 1010bec:      	ubfiz	w17, w15, #3, #2
 1010bf0:      	and	x13, x13, #0x7
 1010bf4:      	ldr	w16, [x7, x16, lsl #2]
 1010bf8:      	ldrb	w6, [x14, x15]
 1010bfc:      	ldr	w13, [x7, x13, lsl #2]
 1010c00:      	lsr	w16, w16, w17
 1010c04:      	add	w17, w15, #0x5
 1010c08:      	add	w13, w13, w15
 1010c0c:      	and	x17, x17, #0x7
 1010c10:      	and	x13, x13, #0xff
 1010c14:      	eor	w16, w16, w6
 1010c18:      	ldrb	w13, [x12, x13]
 1010c1c:      	eor	w13, w13, w16
 1010c20:      	ldr	w16, [x7, x17, lsl #2]
 1010c24:      	strb	w13, [x22, x15]
 1010c28:      	mvn	w13, w6
 1010c2c:      	add	w6, w6, w15
 1010c30:      	add	x15, x15, #0x1
 1010c34:      	add	w16, w6, w16
 1010c38:      	orr	w13, w13, #0x18
 1010c3c:      	cmp	x15, x18
 1010c40:      	ror	w13, w16, w13
 1010c44:      	str	w13, [x7, x17, lsl #2]
 1010c48:      	b.eq	0x1010df4 <.text+0x970>
 1010c4c:      	tst	w15, #0xf
 1010c50:      	b.ne	0x1010be4 <.text+0x760>
 1010c54:      	mov	w13, #0x79b9            // =31161
 1010c58:      	mov	x16, xzr
 1010c5c:      	movk	w13, #0x9e37, lsl #16
 1010c60:      	add	x17, x16, #0x1
 1010c64:      	add	w6, w16, #0x5
 1010c68:      	ldr	w25, [x7, x16, lsl #2]
 1010c6c:      	and	x20, x17, #0x7
 1010c70:      	and	x6, x6, #0x7
 1010c74:      	cmp	x17, #0x8
 1010c78:      	ldr	w20, [x7, x20, lsl #2]
 1010c7c:      	ldr	w6, [x7, x6, lsl #2]
 1010c80:      	ubfx	x28, x20, #16, #8
 1010c84:      	eor	w30, w25, w6
 1010c88:      	add	w20, w25, w20
 1010c8c:      	and	x30, x30, #0xff
 1010c90:      	ldrb	w28, [x12, x28]
 1010c94:      	ldrb	w25, [x12, x30]
 1010c98:      	ubfx	w30, w6, #27, #4
 1010c9c:      	add	w20, w20, w28, lsl #16
 1010ca0:      	add	w25, w13, w25
 1010ca4:      	sub	w28, w21, w30
 1010ca8:      	add	w13, w13, #0x1
 1010cac:      	add	w20, w25, w20
 1010cb0:      	ror	w20, w20, w28
 1010cb4:      	eor	w6, w20, w6
 1010cb8:      	str	w6, [x7, x16, lsl #2]
 1010cbc:      	mov	x16, x17
 1010cc0:      	b.ne	0x1010c60 <.text+0x7dc>
 1010cc4:      	ldr	w16, [x9, #0xc]
 1010cc8:      	ldr	w17, [x9, #0x18]
 1010ccc:      	mov	x13, xzr
 1010cd0:      	ldr	w6, [x9]
 1010cd4:      	str	w16, [x9]
 1010cd8:      	str	w17, [x9, #0xc]
 1010cdc:      	str	w6, [x9, #0x18]
 1010ce0:      	add	w16, w13, #0x5
 1010ce4:      	add	x17, x13, #0x1
 1010ce8:      	ldr	w6, [x7, x13, lsl #2]
 1010cec:      	and	x16, x16, #0x7
 1010cf0:      	and	x20, x17, #0x7
 1010cf4:      	eor	w30, w13, #0x1
 1010cf8:      	ldr	w16, [x7, x16, lsl #2]
 1010cfc:      	ldr	w20, [x7, x20, lsl #2]
 1010d00:      	add	w30, w11, w30
 1010d04:      	cmp	x17, #0x8
 1010d08:      	eor	w25, w6, w16
 1010d0c:      	ubfx	x28, x20, #16, #8
 1010d10:      	add	w6, w6, w30
 1010d14:      	and	w25, w25, #0xff
 1010d18:      	add	w6, w6, w20
 1010d1c:      	eor	x25, x25, #0x1
 1010d20:      	ldrb	w28, [x12, x28]
 1010d24:      	ldrb	w25, [x12, x25]
 1010d28:      	orr	w25, w25, w28, lsl #16
 1010d2c:      	ubfx	w28, w16, #27, #4
 1010d30:      	add	w6, w6, w25
 1010d34:      	sub	w20, w21, w28
 1010d38:      	ror	w6, w6, w20
 1010d3c:      	eor	w16, w6, w16
 1010d40:      	str	w16, [x7, x13, lsl #2]
 1010d44:      	mov	x13, x17
 1010d48:      	b.ne	0x1010ce0 <.text+0x85c>
 1010d4c:      	ldr	w13, [x9, #0xc]
 1010d50:      	ldr	w16, [x9, #0x18]
 1010d54:      	ldr	w17, [x9]
 1010d58:      	str	w13, [x9]
 1010d5c:      	str	w16, [x9, #0xc]
 1010d60:      	str	w17, [x9, #0x18]
 1010d64:      	tbz	w19, #0x0, 0x1010be4 <.text+0x760>
 1010d68:      	mov	x13, xzr
 1010d6c:      	add	w16, w13, #0x5
 1010d70:      	add	x17, x13, #0x1
 1010d74:      	ldr	w6, [x7, x13, lsl #2]
 1010d78:      	and	x16, x16, #0x7
 1010d7c:      	and	x20, x17, #0x7
 1010d80:      	eor	w30, w13, #0x2
 1010d84:      	ldr	w16, [x7, x16, lsl #2]
 1010d88:      	ldr	w20, [x7, x20, lsl #2]
 1010d8c:      	add	w30, w11, w30
 1010d90:      	cmp	x17, #0x8
 1010d94:      	eor	w25, w6, w16
 1010d98:      	ubfx	x28, x20, #16, #8
 1010d9c:      	add	w6, w6, w30
 1010da0:      	and	w25, w25, #0xff
 1010da4:      	add	w6, w6, w20
 1010da8:      	eor	x25, x25, #0x2
 1010dac:      	ldrb	w28, [x12, x28]
 1010db0:      	ldrb	w25, [x12, x25]
 1010db4:      	orr	w25, w25, w28, lsl #16
 1010db8:      	ubfx	w28, w16, #27, #4
 1010dbc:      	add	w6, w6, w25
 1010dc0:      	sub	w20, w21, w28
 1010dc4:      	ror	w6, w6, w20
 1010dc8:      	eor	w16, w6, w16
 1010dcc:      	str	w16, [x7, x13, lsl #2]
 1010dd0:      	mov	x13, x17
 1010dd4:      	b.ne	0x1010d6c <.text+0x8e8>
 1010dd8:      	ldr	w13, [x9, #0xc]
 1010ddc:      	ldr	w16, [x9, #0x18]
 1010de0:      	ldr	w17, [x9]
 1010de4:      	str	w13, [x9]
 1010de8:      	str	w16, [x9, #0xc]
 1010dec:      	str	w17, [x9, #0x18]
 1010df0:      	b	0x1010be4 <.text+0x760>
 1010df4:      	cmp	w18, #0x6
 1010df8:      	b.lo	0x101176c <.text+0x12e8>
 1010dfc:      	ldrh	w20, [sp, #0x1040]
 1010e00:      	cmp	w20, #0x1, lsl #12      // =0x1000
 1010e04:      	b.hi	0x101176c <.text+0x12e8>
 1010e08:      	ldur	w13, [x27, #0x2]
 1010e0c:      	mov	w25, wzr
 1010e10:      	mov	w16, #0x6               // =6
 1010e14:      	str	w13, [sp, #0x30]
 1010e18:      	mov	w13, #0x79f3            // =31219
 1010e1c:      	movk	w13, #0x6d2b, lsl #16
 1010e20:      	cmp	w10, w13
 1010e24:      	b.eq	0x10110d8 <.text+0xc54>
 1010e28:      	cbz	w20, 0x10110d8 <.text+0xc54>
 1010e2c:      	ldr	w14, [x5, #0x24]
 1010e30:      	mov	w13, wzr
 1010e34:      	add	x10, x5, #0x3c
 1010e38:      	and	w24, w24, #0xffff
 1010e3c:      	and	w30, w0, #0xff
 1010e40:      	str	w30, [sp, #0xc]
 1010e44:      	add	w17, w14, w19
 1010e48:      	add	x15, x22, w16, uxtw
 1010e4c:      	add	w28, w16, #0x1
 1010e50:      	and	x17, x17, #0xff
 1010e54:      	ldrb	w17, [x12, x17]
 1010e58:      	ldrb	w0, [x15]
 1010e5c:      	eor	w17, w17, w30
 1010e60:      	eor	w6, w17, w0
 1010e64:      	tbnz	w6, #0x7, 0x1010ed0 <.text+0xa4c>
 1010e68:      	add	w15, w6, #0x1
 1010e6c:      	add	w17, w15, w28
 1010e70:      	add	w0, w15, w13
 1010e74:      	cmp	w17, w18
 1010e78:      	ccmp	w0, w20, #0x2, ls
 1010e7c:      	b.hi	0x101176c <.text+0x12e8>
 1010e80:      	cmp	w6, #0xf
 1010e84:      	b.hs	0x1010f84 <.text+0xb00>
 1010e88:      	mov	w0, w14
 1010e8c:      	mov	w16, w28
 1010e90:      	mov	w25, w13
 1010e94:      	mov	w6, w15
 1010e98:      	mov	w13, w0
 1010e9c:      	ldrb	w15, [x22, w16, uxtw]
 1010ea0:      	subs	w6, w6, #0x1
 1010ea4:      	and	x14, x13, #0xff
 1010ea8:      	add	w16, w16, #0x1
 1010eac:      	and	x13, x13, #0x7ff
 1010eb0:      	ldrb	w14, [x12, x14]
 1010eb4:      	add	w0, w0, #0x1
 1010eb8:      	eor	w14, w14, w15
 1010ebc:      	strb	w14, [x23, w25, uxtw]
 1010ec0:      	add	w25, w25, #0x1
 1010ec4:      	strb	w14, [x10, x13]
 1010ec8:      	b.ne	0x1010e98 <.text+0xa14>
 1010ecc:      	b	0x1010f64 <.text+0xae0>
 1010ed0:      	cmp	w6, #0x9f
 1010ed4:      	b.hi	0x101176c <.text+0x12e8>
 1010ed8:      	add	w16, w16, #0x3
 1010edc:      	cmp	w16, w18
 1010ee0:      	b.hi	0x101176c <.text+0x12e8>
 1010ee4:      	ldrb	w17, [x22, w28, uxtw]
 1010ee8:      	ldrb	w15, [x15, #0x2]
 1010eec:      	mov	w0, #0xe405             // =58373
 1010ef0:      	orr	w15, w17, w15, lsl #8
 1010ef4:      	and	w17, w14, #0xffff
 1010ef8:      	eor	w15, w15, w24
 1010efc:      	cmp	w15, w17
 1010f00:      	b.eq	0x1011938 <.text+0x14b4>
 1010f04:      	eor	w25, w15, w17
 1010f08:      	cmp	w25, #0x800
 1010f0c:      	b.hi	0x1011938 <.text+0x14b4>
 1010f10:      	and	w15, w6, #0x1f
 1010f14:      	add	w6, w15, #0x3
 1010f18:      	add	w17, w6, w13
 1010f1c:      	cmp	w17, w20
 1010f20:      	b.hi	0x1011938 <.text+0x14b4>
 1010f24:      	cmp	w15, #0xd
 1010f28:      	b.hs	0x101102c <.text+0xba8>
 1010f2c:      	neg	w15, w25
 1010f30:      	mov	w0, w14
 1010f34:      	mov	w25, w13
 1010f38:      	add	w14, w15, w0
 1010f3c:      	mov	w13, w0
 1010f40:      	subs	w6, w6, #0x1
 1010f44:      	and	x14, x14, #0x7ff
 1010f48:      	and	x17, x13, #0x7ff
 1010f4c:      	add	w0, w13, #0x1
 1010f50:      	ldrb	w14, [x10, x14]
 1010f54:      	strb	w14, [x23, w25, uxtw]
 1010f58:      	add	w25, w25, #0x1
 1010f5c:      	strb	w14, [x10, x17]
 1010f60:      	b.ne	0x1010f38 <.text+0xab4>
 1010f64:      	cmp	w25, w20
 1010f68:      	str	w0, [x5, #0x24]
 1010f6c:      	b.hs	0x10110d8 <.text+0xc54>
 1010f70:      	cmp	w16, w18
 1010f74:      	mov	w14, w0
 1010f78:      	mov	w13, w25
 1010f7c:      	b.lo	0x1010e44 <.text+0x9c0>
 1010f80:      	b	0x10110d8 <.text+0xc54>
 1010f84:      	mov	w17, #-0x2              // =-2
 1010f88:      	cmn	w13, w6
 1010f8c:      	sub	w17, w17, w16
 1010f90:      	cset	w16, hs
 1010f94:      	cmp	w17, w6
 1010f98:      	b.lo	0x1010e88 <.text+0xa04>
 1010f9c:      	mov	w17, #0xff              // =255
 1010fa0:      	bic	w17, w17, w14
 1010fa4:      	cmp	w6, w17
 1010fa8:      	b.hi	0x1010e88 <.text+0xa04>
 1010fac:      	tbnz	w16, #0x0, 0x1010e88 <.text+0xa04>
 1010fb0:      	eor	w16, w14, #0x7ff
 1010fb4:      	and	w16, w16, #0x7ff
 1010fb8:      	cmp	w16, w6
 1010fbc:      	b.lo	0x1010e88 <.text+0xa04>
 1010fc0:      	mov	w30, w24
 1010fc4:      	and	w24, w15, #0xf0
 1010fc8:      	and	w6, w15, #0xf
 1010fcc:      	add	w0, w14, w24
 1010fd0:      	add	w16, w28, w24
 1010fd4:      	add	w25, w13, w24
 1010fd8:      	and	w17, w15, #0xf0
 1010fdc:      	mov	w27, w14
 1010fe0:      	ldr	q5, [x22, w28, uxtw]
 1010fe4:      	subs	w17, w17, #0x10
 1010fe8:      	and	x1, x27, #0xff
 1010fec:      	add	w28, w28, #0x10
 1010ff0:      	add	w14, w14, #0x10
 1010ff4:      	ldr	q6, [x12, x1]
 1010ff8:      	and	x1, x27, #0x7ff
 1010ffc:      	eor	v5.16b, v6.16b, v5.16b
 1011000:      	str	q5, [x23, w13, uxtw]
 1011004:      	add	w13, w13, #0x10
 1011008:      	str	q5, [x10, x1]
 101100c:      	b.ne	0x1010fdc <.text+0xb58>
 1011010:      	cmp	w15, w24
 1011014:      	add	x27, sp, #0x1, lsl #12  // =0x1000
 1011018:      	mov	w24, w30
 101101c:      	ldr	w30, [sp, #0xc]
 1011020:      	add	x27, x27, #0x40
 1011024:      	b.ne	0x1010e98 <.text+0xa14>
 1011028:      	b	0x1010f64 <.text+0xae0>
 101102c:      	add	w15, w15, #0x2
 1011030:      	eor	w0, w14, #0x7ff
 1011034:      	and	w1, w0, #0x7ff
 1011038:      	cmn	w13, w15
 101103c:      	cset	w17, hs
 1011040:      	cmp	w1, w15
 1011044:      	b.lo	0x1010f2c <.text+0xaa8>
 1011048:      	add	w0, w0, w25
 101104c:      	and	w0, w0, #0x7ff
 1011050:      	cmp	w0, w15
 1011054:      	b.lo	0x1010f2c <.text+0xaa8>
 1011058:      	tbnz	w17, #0x0, 0x1010f2c <.text+0xaa8>
 101105c:      	sub	w15, w14, w25
 1011060:      	and	w17, w14, #0x7ff
 1011064:      	and	x0, x15, #0x7ff
 1011068:      	sub	x17, x17, x0
 101106c:      	cmp	x17, #0x10
 1011070:      	b.lo	0x1010f2c <.text+0xaa8>
 1011074:      	and	x17, x15, #0x7ff
 1011078:      	and	w15, w6, #0x30
 101107c:      	ldr	q5, [x10, x17]
 1011080:      	and	x17, x14, #0x7ff
 1011084:      	cmp	w15, #0x10
 1011088:      	str	q5, [x23, w13, uxtw]
 101108c:      	str	q5, [x10, x17]
 1011090:      	b.eq	0x10110b4 <.text+0xc30>
 1011094:      	add	w17, w14, #0x10
 1011098:      	add	w1, w13, #0x10
 101109c:      	sub	w0, w17, w25
 10110a0:      	and	x17, x17, #0x7ff
 10110a4:      	and	x0, x0, #0x7ff
 10110a8:      	ldr	q5, [x10, x0]
 10110ac:      	str	q5, [x23, w1, uxtw]
 10110b0:      	str	q5, [x10, x17]
 10110b4:      	cmp	w6, w15
 10110b8:      	add	w14, w14, w15
 10110bc:      	add	w13, w13, w15
 10110c0:      	b.ne	0x10110d0 <.text+0xc4c>
 10110c4:      	mov	w0, w14
 10110c8:      	mov	w25, w13
 10110cc:      	b	0x1010f64 <.text+0xae0>
 10110d0:      	and	w6, w6, #0xf
 10110d4:      	b	0x1010f2c <.text+0xaa8>
 10110d8:      	cmp	w25, w20
 10110dc:      	mov	w0, #0xe405             // =58373
 10110e0:      	b.ne	0x1011938 <.text+0x14b4>
 10110e4:      	mov	w1, #0x4190             // =16784
 10110e8:      	cmp	w16, w18
 10110ec:      	mov	w24, #-0x3              // =-3
 10110f0:      	movk	w1, #0x76dc, lsl #16
 10110f4:      	b.ne	0x1011938 <.text+0x14b4>
 10110f8:      	cbz	w20, 0x1011188 <.text+0xd04>
 10110fc:      	ldr	w19, [sp, #0x38]
 1011100:      	ldr	w6, [sp, #0x30]
 1011104:      	mov	w14, #-0x1              // =-1
 1011108:      	add	x10, sp, #0x40
 101110c:      	mov	x13, x20
 1011110:      	ldrb	w15, [x10], #0x1
 1011114:      	subs	x13, x13, #0x1
 1011118:      	eor	w14, w14, w15
 101111c:      	dup	v5.4s, w14
 1011120:      	sbfx	w15, w14, #0, #1
 1011124:      	lsl	w16, w14, #30
 1011128:      	and	w15, w15, w26
 101112c:      	and	v5.16b, v5.16b, v3.16b
 1011130:      	eor	w14, w15, w14, lsr #1
 1011134:      	and	w15, w26, w16, asr #31
 1011138:      	eor	w15, w15, w14, lsr #1
 101113c:      	lsl	w14, w14, #26
 1011140:      	cmeq	v5.4s, v5.4s, #0
 1011144:      	lsl	w16, w15, #26
 1011148:      	and	w14, w1, w14, asr #31
 101114c:      	bic	v5.16b, v4.16b, v5.16b
 1011150:      	and	w16, w26, w16, asr #31
 1011154:      	eor	w15, w16, w15, lsr #6
 1011158:      	ext	v6.16b, v5.16b, v5.16b, #0x8
 101115c:      	eor	v5.8b, v5.8b, v6.8b
 1011160:      	fmov	x17, d5
 1011164:      	lsr	x16, x17, #32
 1011168:      	eor	w14, w17, w14
 101116c:      	eor	w14, w14, w15
 1011170:      	eor	w14, w14, w16
 1011174:      	b.ne	0x1011110 <.text+0xc8c>
 1011178:      	eor	w10, w14, w6
 101117c:      	cmn	w10, #0x1
 1011180:      	b.eq	0x1011198 <.text+0xd14>
 1011184:      	b	0x101176c <.text+0x12e8>
 1011188:      	ldr	w19, [sp, #0x38]
 101118c:      	ldr	w10, [sp, #0x30]
 1011190:      	cbnz	w10, 0x1011938 <.text+0x14b4>
 1011194:      	mov	w6, wzr
 1011198:      	mov	w10, #0x3               // =3
 101119c:      	stp	w6, w20, [x5, #0x30]
 10111a0:      	str	w10, [x5, #0x2c]
 10111a4:      	cbnz	w19, 0x1011280 <.text+0xdfc>
 10111a8:      	ldrb	w10, [sp, #0x4b]
 10111ac:      	mov	w0, #0xe407             // =58375
 10111b0:      	cmp	w10, #0xa
 10111b4:      	b.ne	0x1011938 <.text+0x14b4>
 10111b8:      	cmp	w20, #0xc
 10111bc:      	b.lo	0x1011938 <.text+0x14b4>
 10111c0:      	ldr	w10, [sp, #0x40]
 10111c4:      	mov	w13, #0x5443            // =21571
 10111c8:      	movk	w13, #0x3558, lsl #16
 10111cc:      	cmp	w10, w13
 10111d0:      	b.ne	0x1011938 <.text+0x14b4>
 10111d4:      	ldr	x10, [sp, #0x18]
 10111d8:      	tst	w10, #0xff
 10111dc:      	b.ne	0x1011938 <.text+0x14b4>
 10111e0:      	ldrb	w10, [sp, #0x44]
 10111e4:      	and	w10, w10, #0xff
 10111e8:      	cmp	w10, #0x3a
 10111ec:      	b.ne	0x1011938 <.text+0x14b4>
 10111f0:      	ldrb	w10, [sp, #0x47]
 10111f4:      	cmp	w10, #0x3a
 10111f8:      	b.ne	0x1011938 <.text+0x14b4>
 10111fc:      	ldrb	w10, [sp, #0x45]
 1011200:      	sub	w13, w10, #0x41
 1011204:      	cmp	w13, #0x5
 1011208:      	b.hi	0x1011938 <.text+0x14b4>
 101120c:      	ldrb	w13, [sp, #0x46]
 1011210:      	sub	w13, w13, #0x30
 1011214:      	cmp	w13, #0x9
 1011218:      	b.hi	0x1011938 <.text+0x14b4>
 101121c:      	ldrb	w14, [sp, #0x48]
 1011220:      	sub	w15, w14, #0x30
 1011224:      	cmp	w15, #0x9
 1011228:      	b.hi	0x1011938 <.text+0x14b4>
 101122c:      	ldrb	w15, [sp, #0x49]
 1011230:      	sub	w16, w15, #0x30
 1011234:      	cmp	w16, #0x9
 1011238:      	b.hi	0x1011938 <.text+0x14b4>
 101123c:      	ldrb	w16, [sp, #0x4a]
 1011240:      	sub	w17, w16, #0x30
 1011244:      	cmp	w17, #0x9
 1011248:      	b.hi	0x1011938 <.text+0x14b4>
 101124c:      	mov	w17, #0xa               // =10
 1011250:      	lsl	w10, w10, #4
 1011254:      	ldr	w19, [sp, #0x38]
 1011258:      	mul	w15, w15, w17
 101125c:      	mov	w17, #0x64              // =100
 1011260:      	madd	w14, w14, w17, w15
 1011264:      	sub	w10, w10, #0x370
 1011268:      	mov	w15, #-0x14d0           // =-5328
 101126c:      	add	w15, w16, w15
 1011270:      	orr	w10, w10, w13
 1011274:      	str	w10, [sp, #0x28]
 1011278:      	add	w10, w14, w15
 101127c:      	str	w10, [sp, #0x2c]
 1011280:      	cbz	w20, 0x1011300 <.text+0xe7c>
 1011284:      	mov	w14, #-0x1              // =-1
 1011288:      	add	x10, sp, #0x40
 101128c:      	mov	x13, x20
 1011290:      	ldrb	w15, [x10], #0x1
 1011294:      	subs	x13, x13, #0x1
 1011298:      	eor	w14, w14, w15
 101129c:      	dup	v5.4s, w14
 10112a0:      	sbfx	w15, w14, #0, #1
 10112a4:      	lsl	w16, w14, #30
 10112a8:      	and	w15, w15, w26
 10112ac:      	and	v5.16b, v5.16b, v3.16b
 10112b0:      	eor	w14, w15, w14, lsr #1
 10112b4:      	and	w15, w26, w16, asr #31
 10112b8:      	eor	w15, w15, w14, lsr #1
 10112bc:      	lsl	w14, w14, #26
 10112c0:      	cmeq	v5.4s, v5.4s, #0
 10112c4:      	lsl	w16, w15, #26
 10112c8:      	and	w14, w1, w14, asr #31
 10112cc:      	bic	v5.16b, v4.16b, v5.16b
 10112d0:      	and	w16, w26, w16, asr #31
 10112d4:      	eor	w15, w16, w15, lsr #6
 10112d8:      	ext	v6.16b, v5.16b, v5.16b, #0x8
 10112dc:      	eor	v5.8b, v5.8b, v6.8b
 10112e0:      	fmov	x17, d5
 10112e4:      	lsr	x16, x17, #32
 10112e8:      	eor	w14, w17, w14
 10112ec:      	eor	w14, w14, w15
 10112f0:      	eor	w14, w14, w16
 10112f4:      	b.ne	0x1011290 <.text+0xe0c>
 10112f8:      	mvn	w10, w14
 10112fc:      	b	0x1011304 <.text+0xe80>
 1011300:      	mov	w10, wzr
 1011304:      	cmp	w10, w6
 1011308:      	b.ne	0x101176c <.text+0x12e8>
 101130c:      	ldr	w10, [sp, #0x34]
 1011310:      	tbnz	w10, #0x1, 0x101140c <.text+0xf88>
 1011314:      	cbz	w20, 0x101145c <.text+0xfd8>
 1011318:      	mov	x10, xzr
 101131c:      	b	0x101132c <.text+0xea8>
 1011320:      	add	x10, x10, #0x1
 1011324:      	cmp	x10, x20
 1011328:      	b.eq	0x1011448 <.text+0xfc4>
 101132c:      	ldrb	w13, [x23, x10]
 1011330:      	ldr	w14, [x5, #0x20]
 1011334:      	add	w15, w13, w10
 1011338:      	add	w14, w14, w10
 101133c:      	and	x15, x15, #0xff
 1011340:      	and	w16, w14, #0x7
 1011344:      	add	w14, w14, #0x3
 1011348:      	ldrb	w15, [x12, x15]
 101134c:      	ldr	w17, [x5, w16, uxtw #2]
 1011350:      	and	w14, w14, #0x7
 1011354:      	ldr	w14, [x5, w14, uxtw #2]
 1011358:      	orr	w15, w13, w15, lsl #8
 101135c:      	and	w13, w13, #0xf
 1011360:      	sub	w13, w24, w13
 1011364:      	eor	w15, w15, w17
 1011368:      	ror	w13, w15, w13
 101136c:      	mov	w15, #0x1f              // =31
 1011370:      	bics	wzr, w15, w10
 1011374:      	add	w13, w13, w14
 1011378:      	str	w13, [x5, w16, uxtw #2]
 101137c:      	b.ne	0x1011320 <.text+0xe9c>
 1011380:      	mov	w15, #0x79b9            // =31161
 1011384:      	mov	x13, x5
 1011388:      	mov	w14, #0x5               // =5
 101138c:      	movk	w15, #0x9e37, lsl #16
 1011390:      	sub	w16, w14, #0x4
 1011394:      	and	x17, x14, #0x7
 1011398:      	ldr	w0, [x13]
 101139c:      	and	x16, x16, #0x7
 10113a0:      	ldr	w17, [x5, x17, lsl #2]
 10113a4:      	add	x14, x14, #0x1
 10113a8:      	ldr	w16, [x5, x16, lsl #2]
 10113ac:      	cmp	x14, #0xd
 10113b0:      	eor	w6, w17, w0
 10113b4:      	ubfx	x1, x16, #16, #8
 10113b8:      	and	x6, x6, #0xff
 10113bc:      	add	w16, w0, w16
 10113c0:      	ldrb	w6, [x12, x6]
 10113c4:      	ubfx	w0, w17, #27, #4
 10113c8:      	ldrb	w1, [x12, x1]
 10113cc:      	sub	w0, w21, w0
 10113d0:      	add	w16, w16, w1, lsl #16
 10113d4:      	add	w1, w15, w6
 10113d8:      	add	w15, w15, #0x1
 10113dc:      	add	w16, w1, w16
 10113e0:      	ror	w16, w16, w0
 10113e4:      	eor	w16, w16, w17
 10113e8:      	str	w16, [x13], #0x4
 10113ec:      	b.ne	0x1011390 <.text+0xf0c>
 10113f0:      	ldr	w13, [x5, #0xc]
 10113f4:      	ldr	w14, [x5, #0x18]
 10113f8:      	ldr	w15, [x5]
 10113fc:      	str	w13, [x5]
 1011400:      	str	w14, [x5, #0xc]
 1011404:      	str	w15, [x5, #0x18]
 1011408:      	b	0x1011320 <.text+0xe9c>
 101140c:      	mov	x10, xzr
 1011410:      	add	x13, x5, x10
 1011414:      	add	x10, x10, #0x20
 1011418:      	add	x14, x13, #0x83c
 101141c:      	add	x15, x13, #0x84c
 1011420:      	cmp	x10, #0x800
 1011424:      	ldr	q5, [x14]
 1011428:      	ldr	q6, [x15]
 101142c:      	stur	q5, [x13, #0x3c]
 1011430:      	stur	q6, [x13, #0x4c]
 1011434:      	b.ne	0x1011410 <.text+0xf8c>
 1011438:      	ldr	w10, [x5, #0x38]
 101143c:      	str	w10, [x5, #0x24]
 1011440:      	ldr	w10, [sp, #0x14]
 1011444:      	b	0x1011608 <.text+0x1184>
 1011448:      	ldr	w10, [x5, #0x18]
 101144c:      	ldr	w6, [x5, #0x30]
 1011450:      	str	w10, [sp, #0x20]
 1011454:      	ldr	w10, [x5, #0x1c]
 1011458:      	str	w10, [sp, #0x24]
 101145c:      	ldp	w10, w13, [sp, #0x20]
 1011460:      	mov	w14, #0x79b9            // =31161
 1011464:      	movk	w14, #0x9e37, lsl #16
 1011468:      	eor	w10, w6, w10
 101146c:      	add	w13, w13, w20
 1011470:      	stp	w10, w13, [x5, #0x18]
 1011474:      	mov	x10, x5
 1011478:      	mov	w13, #0x5               // =5
 101147c:      	sub	w15, w13, #0x4
 1011480:      	and	x16, x13, #0x7
 1011484:      	ldr	w17, [x10]
 1011488:      	and	x15, x15, #0x7
 101148c:      	ldr	w16, [x5, x16, lsl #2]
 1011490:      	add	x13, x13, #0x1
 1011494:      	ldr	w15, [x5, x15, lsl #2]
 1011498:      	cmp	x13, #0xd
 101149c:      	eor	w1, w16, w17
 10114a0:      	ubfx	x0, x15, #16, #8
 10114a4:      	and	x1, x1, #0xff
 10114a8:      	add	w15, w17, w15
 10114ac:      	ldrb	w1, [x12, x1]
 10114b0:      	ubfx	w17, w16, #27, #4
 10114b4:      	ldrb	w0, [x12, x0]
 10114b8:      	sub	w17, w21, w17
 10114bc:      	add	w15, w15, w0, lsl #16
 10114c0:      	add	w0, w14, w1
 10114c4:      	add	w14, w14, #0x1
 10114c8:      	add	w15, w0, w15
 10114cc:      	ror	w15, w15, w17
 10114d0:      	eor	w15, w15, w16
 10114d4:      	str	w15, [x10], #0x4
 10114d8:      	b.ne	0x101147c <.text+0xff8>
 10114dc:      	ldr	w13, [x5, #0xc]
 10114e0:      	ldr	w14, [x5, #0x18]
 10114e4:      	mov	x10, xzr
 10114e8:      	ldr	w15, [x5]
 10114ec:      	str	w13, [x5]
 10114f0:      	str	w14, [x5, #0xc]
 10114f4:      	str	w15, [x5, #0x18]
 10114f8:      	add	w13, w10, #0x5
 10114fc:      	add	x14, x10, #0x1
 1011500:      	ldr	w15, [x5, x10, lsl #2]
 1011504:      	and	x13, x13, #0x7
 1011508:      	and	x16, x14, #0x7
 101150c:      	eor	w1, w10, #0x1
 1011510:      	ldr	w13, [x5, x13, lsl #2]
 1011514:      	ldr	w16, [x5, x16, lsl #2]
 1011518:      	add	w1, w11, w1
 101151c:      	cmp	x14, #0x8
 1011520:      	eor	w17, w13, w15
 1011524:      	ubfx	x0, x16, #16, #8
 1011528:      	add	w15, w15, w1
 101152c:      	and	w17, w17, #0xff
 1011530:      	add	w15, w15, w16
 1011534:      	eor	x17, x17, #0x1
 1011538:      	ldrb	w0, [x12, x0]
 101153c:      	ldrb	w17, [x12, x17]
 1011540:      	orr	w17, w17, w0, lsl #16
 1011544:      	ubfx	w0, w13, #27, #4
 1011548:      	add	w15, w15, w17
 101154c:      	sub	w16, w21, w0
 1011550:      	ror	w15, w15, w16
 1011554:      	eor	w13, w15, w13
 1011558:      	str	w13, [x5, x10, lsl #2]
 101155c:      	mov	x10, x14
 1011560:      	b.ne	0x10114f8 <.text+0x1074>
 1011564:      	ldr	w13, [x5, #0xc]
 1011568:      	ldr	w14, [x5, #0x18]
 101156c:      	mov	x10, xzr
 1011570:      	ldr	w15, [x5]
 1011574:      	str	w13, [x5]
 1011578:      	str	w14, [x5, #0xc]
 101157c:      	str	w15, [x5, #0x18]
 1011580:      	add	w13, w10, #0x5
 1011584:      	add	x14, x10, #0x1
 1011588:      	ldr	w15, [x5, x10, lsl #2]
 101158c:      	and	x13, x13, #0x7
 1011590:      	and	x16, x14, #0x7
 1011594:      	eor	w1, w10, #0x2
 1011598:      	ldr	w13, [x5, x13, lsl #2]
 101159c:      	ldr	w16, [x5, x16, lsl #2]
 10115a0:      	add	w1, w11, w1
 10115a4:      	cmp	x14, #0x8
 10115a8:      	eor	w17, w13, w15
 10115ac:      	ubfx	x0, x16, #16, #8
 10115b0:      	add	w15, w15, w1
 10115b4:      	and	w17, w17, #0xff
 10115b8:      	add	w15, w15, w16
 10115bc:      	eor	x17, x17, #0x2
 10115c0:      	ldrb	w0, [x12, x0]
 10115c4:      	ldrb	w17, [x12, x17]
 10115c8:      	orr	w17, w17, w0, lsl #16
 10115cc:      	ubfx	w0, w13, #27, #4
 10115d0:      	add	w15, w15, w17
 10115d4:      	sub	w16, w21, w0
 10115d8:      	ror	w15, w15, w16
 10115dc:      	eor	w13, w15, w13
 10115e0:      	str	w13, [x5, x10, lsl #2]
 10115e4:      	mov	x10, x14
 10115e8:      	b.ne	0x1011580 <.text+0x10fc>
 10115ec:      	ldr	w10, [x5, #0xc]
 10115f0:      	ldr	w13, [x5, #0x18]
 10115f4:      	ldr	w14, [x5]
 10115f8:      	str	w10, [x5]
 10115fc:      	ldr	w10, [x5, #0x20]
 1011600:      	str	w13, [x5, #0xc]
 1011604:      	str	w14, [x5, #0x18]
 1011608:      	add	w10, w10, #0x1
 101160c:      	ldr	w15, [sp, #0x10]
 1011610:      	str	wzr, [x5, #0x2c]
 1011614:      	cmn	w10, #0x1
 1011618:      	str	w10, [x5, #0x20]
 101161c:      	b.eq	0x101176c <.text+0x12e8>
 1011620:      	ldr	w10, [sp, #0x3c]
 1011624:      	add	w19, w19, #0x1
 1011628:      	add	x17, sp, #0x2, lsl #12  // =0x2000
 101162c:      	cmp	w19, w15
 1011630:      	mov	w16, #0x103c            // =4156
 1011634:      	add	x17, x17, #0x40
 1011638:      	add	w10, w18, w10
 101163c:      	mov	w18, #0x843             // =2115
 1011640:      	b.ne	0x1010a10 <.text+0x58c>
 1011644:      	b	0x1011650 <.text+0x11cc>
 1011648:      	str	xzr, [sp, #0x28]
 101164c:      	mov	w10, #0x80              // =128
 1011650:      	cmp	w10, w3
 1011654:      	b.ne	0x1011774 <.text+0x12f0>
 1011658:      	ldp	q4, q5, [x8]
 101165c:      	adrp	x8, 0x1000000
 1011660:      	adrp	x9, 0x1000000
 1011664:      	ldr	q6, [x8, #0x270]
 1011668:      	adrp	x8, 0x1000000
 101166c:      	adrp	x10, 0x1000000
 1011670:      	ldr	q1, [x9, #0x230]
 1011674:      	add	x9, sp, #0x2, lsl #12   // =0x2000
 1011678:      	ext	v4.16b, v5.16b, v4.16b, #0x8
 101167c:      	ldr	q5, [x8, #0x160]
 1011680:      	mov	w11, #0x1044            // =4164
 1011684:      	add	x9, x9, #0x40
 1011688:      	ldr	q2, [x10, #0x220]
 101168c:      	adrp	x8, 0x1000000
 1011690:      	ldr	q3, [x9, x11]
 1011694:      	adrp	x10, 0x1000000
 1011698:      	adrp	x11, 0x1000000
 101169c:      	ldr	q17, [x8, #0x1c0]
 10116a0:      	adrp	x8, 0x1000000
 10116a4:      	ushl	v6.4s, v0.4s, v6.4s
 10116a8:      	ushl	v5.4s, v0.4s, v5.4s
 10116ac:      	ldr	q7, [x10, #0x170]
 10116b0:      	ldr	q16, [x11, #0x2b0]
 10116b4:      	ushl	v1.4s, v0.4s, v1.4s
 10116b8:      	ushl	v0.4s, v0.4s, v2.4s
 10116bc:      	ldr	q2, [x8, #0x260]
 10116c0:      	ushl	v7.4s, v3.4s, v7.4s
 10116c4:      	ushl	v3.4s, v3.4s, v16.4s
 10116c8:      	ushl	v16.4s, v4.4s, v17.4s
 10116cc:      	ushl	v2.4s, v4.4s, v2.4s
 10116d0:      	orr	v5.16b, v5.16b, v6.16b
 10116d4:      	ldr	d4, [sp, #0x2060]
 10116d8:      	ldr	q6, [sp, #0x2050]
 10116dc:      	orr	v0.16b, v0.16b, v1.16b
 10116e0:      	ldr	w8, [sp, #0x2064]
 10116e4:      	orr	v1.16b, v3.16b, v7.16b
 10116e8:      	dup	v3.4s, v4.s[0]
 10116ec:      	ldr	q4, [sp, #0x2040]
 10116f0:      	orr	v2.16b, v2.16b, v16.16b
 10116f4:      	eor	v5.16b, v5.16b, v6.16b
 10116f8:      	and	w10, w8, #0x7ff
 10116fc:      	eor	v0.16b, v0.16b, v4.16b
 1011700:      	cmp	w10, #0x5f
 1011704:      	add	x9, x9, #0x3c
 1011708:      	eor	v1.16b, v1.16b, v3.16b
 101170c:      	eor	v2.16b, v5.16b, v2.16b
 1011710:      	eor	v0.16b, v0.16b, v1.16b
 1011714:      	eor	v1.16b, v2.16b, v3.16b
 1011718:      	stp	q0, q1, [x29, #-0x30]
 101171c:      	b.lo	0x1011784 <.text+0x1300>
 1011720:      	ldp	w24, w23, [sp, #0x28]
 1011724:      	mov	x19, x4
 1011728:      	mov	w10, wzr
 101172c:      	mov	w11, wzr
 1011730:      	sub	x12, x29, #0x30
 1011734:      	and	x13, x8, #0x7ff
 1011738:      	and	w14, w10, #0x18
 101173c:      	and	w15, w11, #0x7
 1011740:      	ldrb	w13, [x9, x13]
 1011744:      	ldr	w16, [x12, w15, uxtw #2]
 1011748:      	add	w11, w11, #0x1
 101174c:      	cmp	w11, #0x40
 1011750:      	add	w10, w10, #0x8
 1011754:      	add	w8, w8, #0x1f
 1011758:      	lsl	w13, w13, w14
 101175c:      	eor	w13, w13, w16
 1011760:      	str	w13, [x12, w15, uxtw #2]
 1011764:      	b.ne	0x1011734 <.text+0x12b0>
 1011768:      	b	0x1011914 <.text+0x1490>
 101176c:      	mov	w0, #0xe405             // =58373
 1011770:      	b	0x1011938 <.text+0x14b4>
 1011774:      	mov	w0, #0xe406             // =58374
 1011778:      	b	0x1011938 <.text+0x14b4>
 101177c:      	mov	w0, #0xe404             // =58372
 1011780:      	b	0x1011938 <.text+0x14b4>
 1011784:      	movi	v3.4s, #0x18
 1011788:      	movi	v4.4s, #0x10
 101178c:      	adrp	x10, 0x1000000
 1011790:      	adrp	x11, 0x1000000
 1011794:      	adrp	x12, 0x1000000
 1011798:      	adrp	x13, 0x1000000
 101179c:      	ldp	q5, q2, [x29, #-0x10]
 10117a0:      	ldr	q0, [x10, #0x180]
 10117a4:      	ldp	q17, q16, [x29, #-0x30]
 10117a8:      	ldr	q1, [x11, #0x190]
 10117ac:      	ldp	w24, w23, [sp, #0x28]
 10117b0:      	ldr	q6, [x12, #0x1d0]
 10117b4:      	ldr	q7, [x13, #0x1f0]
 10117b8:      	mov	w10, wzr
 10117bc:      	add	w11, w8, w10
 10117c0:      	shl	v22.4s, v1.4s, #0x3
 10117c4:      	shl	v23.4s, v0.4s, #0x3
 10117c8:      	add	w14, w11, #0x5d
 10117cc:      	add	w15, w11, #0x7c
 10117d0:      	add	w17, w11, #0xba
 10117d4:      	add	w0, w11, #0xf8
 10117d8:      	add	w2, w11, #0x136
 10117dc:      	add	w5, w11, #0x174
 10117e0:      	add	w12, w11, #0x1f
 10117e4:      	add	w13, w11, #0x3e
 10117e8:      	add	w16, w11, #0x9b
 10117ec:      	add	w18, w11, #0xd9
 10117f0:      	add	w1, w11, #0x117
 10117f4:      	add	w3, w11, #0x155
 10117f8:      	add	w6, w11, #0x193
 10117fc:      	add	w7, w11, #0x1b2
 1011800:      	add	w19, w11, #0x1d1
 1011804:      	and	x20, x11, #0x7ff
 1011808:      	and	x22, x14, #0x7ff
 101180c:      	and	x11, x15, #0x7ff
 1011810:      	and	x14, x17, #0x7ff
 1011814:      	and	x17, x0, #0x7ff
 1011818:      	and	x0, x2, #0x7ff
 101181c:      	and	x2, x5, #0x7ff
 1011820:      	and	x21, x12, #0x7ff
 1011824:      	and	x15, x16, #0x7ff
 1011828:      	and	x16, x18, #0x7ff
 101182c:      	and	x18, x1, #0x7ff
 1011830:      	and	x1, x3, #0x7ff
 1011834:      	and	x3, x6, #0x7ff
 1011838:      	ldr	b18, [x9, x20]
 101183c:      	ldr	b19, [x9, x2]
 1011840:      	ldr	b20, [x9, x17]
 1011844:      	ldr	b21, [x9, x11]
 1011848:      	add	x6, x9, x21
 101184c:      	add	x15, x9, x15
 1011850:      	add	x17, x9, x18
 1011854:      	add	x18, x9, x3
 1011858:      	ld1	{ v18.b }[4], [x6]
 101185c:      	ld1	{ v19.b }[4], [x18]
 1011860:      	ld1	{ v20.b }[4], [x17]
 1011864:      	ld1	{ v21.b }[4], [x15]
 1011868:      	and	x13, x13, #0x7ff
 101186c:      	and	x5, x7, #0x7ff
 1011870:      	add	x7, x9, x13
 1011874:      	add	x11, x9, x14
 1011878:      	add	x14, x9, x16
 101187c:      	add	x16, x9, x0
 1011880:      	add	x18, x9, x5
 1011884:      	ld1	{ v18.b }[8], [x7]
 1011888:      	ld1	{ v19.b }[8], [x18]
 101188c:      	ld1	{ v20.b }[8], [x16]
 1011890:      	shl	v24.4s, v7.4s, #0x3
 1011894:      	ld1	{ v21.b }[8], [x11]
 1011898:      	shl	v25.4s, v6.4s, #0x3
 101189c:      	and	x12, x19, #0x7ff
 10118a0:      	add	x13, x9, x22
 10118a4:      	add	x17, x9, x1
 10118a8:      	add	x12, x9, x12
 10118ac:      	ld1	{ v18.b }[12], [x13]
 10118b0:      	ld1	{ v19.b }[12], [x12]
 10118b4:      	ld1	{ v20.b }[12], [x17]
 10118b8:      	and	v24.16b, v24.16b, v3.16b
 10118bc:      	and	v23.16b, v23.16b, v3.16b
 10118c0:      	and	v22.16b, v22.16b, v3.16b
 10118c4:      	ld1	{ v21.b }[12], [x14]
 10118c8:      	and	v25.16b, v25.16b, v3.16b
 10118cc:      	add	v7.4s, v7.4s, v4.4s
 10118d0:      	add	v6.4s, v6.4s, v4.4s
 10118d4:      	add	v1.4s, v1.4s, v4.4s
 10118d8:      	add	v0.4s, v0.4s, v4.4s
 10118dc:      	ushl	v20.4s, v20.4s, v22.4s
 10118e0:      	ushl	v19.4s, v19.4s, v23.4s
 10118e4:      	ushl	v18.4s, v18.4s, v24.4s
 10118e8:      	ushl	v21.4s, v21.4s, v25.4s
 10118ec:      	add	w10, w10, #0x1f0
 10118f0:      	cmp	w10, #0x7c0
 10118f4:      	eor	v17.16b, v18.16b, v17.16b
 10118f8:      	eor	v2.16b, v19.16b, v2.16b
 10118fc:      	eor	v5.16b, v20.16b, v5.16b
 1011900:      	eor	v16.16b, v21.16b, v16.16b
 1011904:      	b.ne	0x10117bc <.text+0x1338>
 1011908:      	mov	x19, x4
 101190c:      	stp	q17, q16, [x29, #-0x30]
 1011910:      	stp	q5, q2, [x29, #-0x10]
 1011914:      	sub	x0, x29, #0x30
 1011918:      	mov	w1, #0x10               // =16
 101191c:      	bl	0x101195c <.text+0x14d8>
 1011920:      	ldp	q0, q1, [x29, #-0x30]
 1011924:      	mov	w0, #0x28               // =40
 1011928:      	stp	w24, w23, [x19, #0x20]
 101192c:      	stp	q0, q1, [x19]
 1011930:      	b	0x1011938 <.text+0x14b4>
 1011934:      	mov	w0, #0xe403             // =58371
 1011938:      	add	sp, sp, #0x4, lsl #12   // =0x4000
 101193c:      	add	sp, sp, #0xf0
 1011940:      	ldp	x20, x19, [sp, #0x50]
 1011944:      	ldp	x22, x21, [sp, #0x40]
 1011948:      	ldp	x24, x23, [sp, #0x30]
 101194c:      	ldp	x26, x25, [sp, #0x20]
 1011950:      	ldp	x28, x27, [sp, #0x10]
 1011954:      	ldp	x29, x30, [sp], #0x60
 1011958:      	ret
 101195c:      	mov	w10, #0x79b9            // =31161
 1011960:      	mov	w8, wzr
 1011964:      	nop
 1011968:      	adr	x9, 0x10002c8
 101196c:      	movk	w10, #0x9e37, lsl #16
 1011970:      	mov	w11, #-0x5              // =-5
 1011974:      	mov	x12, xzr
 1011978:      	add	x13, x12, #0x1
 101197c:      	add	w14, w12, #0x5
 1011980:      	ldr	w15, [x0, x12, lsl #2]
 1011984:      	and	x16, x13, #0x7
 1011988:      	and	x14, x14, #0x7
 101198c:      	eor	w2, w8, w12
 1011990:      	ldr	w16, [x0, x16, lsl #2]
 1011994:      	ldr	w14, [x0, x14, lsl #2]
 1011998:      	eor	w17, w15, w8
 101199c:      	add	w15, w2, w15
 10119a0:      	cmp	x13, #0x8
 10119a4:      	eor	w17, w17, w14
 10119a8:      	ubfx	x18, x16, #16, #8
 10119ac:      	add	w15, w15, w16
 10119b0:      	and	x17, x17, #0xff
 10119b4:      	ubfx	w16, w14, #27, #4
 10119b8:      	add	w15, w15, w10
 10119bc:      	ldrb	w17, [x9, x17]
 10119c0:      	ldrb	w18, [x9, x18]
 10119c4:      	sub	w16, w11, w16
 10119c8:      	orr	w17, w17, w18, lsl #16
 10119cc:      	add	w15, w15, w17
 10119d0:      	ror	w15, w15, w16
 10119d4:      	eor	w14, w15, w14
 10119d8:      	str	w14, [x0, x12, lsl #2]
 10119dc:      	mov	x12, x13
 10119e0:      	b.ne	0x1011978 <.text+0x14f4>
 10119e4:      	ldr	w12, [x0, #0xc]
 10119e8:      	ldr	w13, [x0, #0x18]
 10119ec:      	add	w8, w8, #0x1
 10119f0:      	ldr	w14, [x0]
 10119f4:      	cmp	w8, w1
 10119f8:      	str	w12, [x0]
 10119fc:      	str	w13, [x0, #0xc]
 1011a00:      	str	w14, [x0, #0x18]
 1011a04:      	b.ne	0x1011974 <.text+0x14f0>
 1011a08:      	ret
