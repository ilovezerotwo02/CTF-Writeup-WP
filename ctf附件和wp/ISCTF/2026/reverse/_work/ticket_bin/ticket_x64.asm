
ticket_bin/x86_64_libticket.so:	file format elf64-x86-64

Disassembly of section .text:

0000000000002370 <.text>:
    2370: 48 8d 3d 79 18 00 00         	lea	rdi, [rip + 0x1879]     # 0x3bf0
    2377: e9 34 08 00 00               	jmp	0x2bb0 <__cxa_finalize@plt>
    237c: 0f 1f 40 00                  	nop	dword ptr [rax]
    2380: c3                           	ret
    2381: 66 66 66 66 66 66 2e 0f 1f 84 00 00 00 00 00 	nop	word ptr cs:[rax + rax]
    2390: e9 eb ff ff ff               	jmp	0x2380 <.text+0x10>
    2395: 66 66 2e 0f 1f 84 00 00 00 00 00     	nop	word ptr cs:[rax + rax]
    23a0: 48 85 ff                     	test	rdi, rdi
    23a3: 74 02                        	je	0x23a7 <.text+0x37>
    23a5: ff e7                        	jmp	rdi
    23a7: c3                           	ret
    23a8: 0f 1f 84 00 00 00 00 00      	nop	dword ptr [rax + rax]
    23b0: 48 89 fe                     	mov	rsi, rdi
    23b3: 48 8d 3d e6 ff ff ff         	lea	rdi, [rip - 0x1a]       # 0x23a0 <.text+0x30>
    23ba: 48 8d 15 2f 18 00 00         	lea	rdx, [rip + 0x182f]     # 0x3bf0
    23c1: e9 fa 07 00 00               	jmp	0x2bc0 <__cxa_atexit@plt>
    23c6: 66 2e 0f 1f 84 00 00 00 00 00	nop	word ptr cs:[rax + rax]
    23d0: 48 8d 0d 19 18 00 00         	lea	rcx, [rip + 0x1819]     # 0x3bf0
    23d7: e9 f4 07 00 00               	jmp	0x2bd0 <__register_atfork@plt>
    23dc: cc                           	int3
    23dd: cc                           	int3
    23de: cc                           	int3
    23df: cc                           	int3
    23e0: 31 c0                        	xor	eax, eax
    23e2: 83 fe 27                     	cmp	esi, 0x27
    23e5: 75 15                        	jne	0x23fc <.text+0x8c>
    23e7: b9 49 53 43 54               	mov	ecx, 0x54435349
    23ec: 33 0f                        	xor	ecx, dword ptr [rdi]
    23ee: 0f b7 57 04                  	movzx	edx, word ptr [rdi + 0x4]
    23f2: 81 f2 46 7b 00 00            	xor	edx, 0x7b46
    23f8: 09 ca                        	or	edx, ecx
    23fa: 74 01                        	je	0x23fd <.text+0x8d>
    23fc: c3                           	ret
    23fd: 80 7f 26 7d                  	cmp	byte ptr [rdi + 0x26], 0x7d
    2401: 75 f9                        	jne	0x23fc <.text+0x8c>
    2403: 31 c9                        	xor	ecx, ecx
    2405: 66 66 2e 0f 1f 84 00 00 00 00 00     	nop	word ptr cs:[rax + rax]
    2410: 0f b6 44 0f 06               	movzx	eax, byte ptr [rdi + rcx + 0x6]
    2415: 04 81                        	add	al, -0x7f
    2417: 3c a1                        	cmp	al, -0x5f
    2419: 76 32                        	jbe	0x244d <.text+0xdd>
    241b: 0f b6 44 0f 07               	movzx	eax, byte ptr [rdi + rcx + 0x7]
    2420: 04 81                        	add	al, -0x7f
    2422: 3c a2                        	cmp	al, -0x5e
    2424: 72 27                        	jb	0x244d <.text+0xdd>
    2426: 0f b6 44 0f 08               	movzx	eax, byte ptr [rdi + rcx + 0x8]
    242b: 04 81                        	add	al, -0x7f
    242d: 3c a2                        	cmp	al, -0x5e
    242f: 72 1c                        	jb	0x244d <.text+0xdd>
    2431: 0f b6 44 0f 09               	movzx	eax, byte ptr [rdi + rcx + 0x9]
    2436: 04 81                        	add	al, -0x7f
    2438: 3c a2                        	cmp	al, -0x5e
    243a: 72 11                        	jb	0x244d <.text+0xdd>
    243c: 48 83 c1 04                  	add	rcx, 0x4
    2440: b8 01 00 00 00               	mov	eax, 0x1
    2445: 48 83 f9 20                  	cmp	rcx, 0x20
    2449: 75 c5                        	jne	0x2410 <.text+0xa0>
    244b: eb af                        	jmp	0x23fc <.text+0x8c>
    244d: 31 c0                        	xor	eax, eax
    244f: c3                           	ret
    2450: 48 81 ec 68 17 00 00         	sub	rsp, 0x1768
    2457: 0f 57 c0                     	xorps	xmm0, xmm0
    245a: 0f 29 44 24 a0               	movaps	xmmword ptr [rsp - 0x60], xmm0
    245f: 0f 29 44 24 b0               	movaps	xmmword ptr [rsp - 0x50], xmm0
    2464: 0f 29 44 24 c0               	movaps	xmmword ptr [rsp - 0x40], xmm0
    2469: 0f 29 44 24 d0               	movaps	xmmword ptr [rsp - 0x30], xmm0
    246e: 0f 29 44 24 e0               	movaps	xmmword ptr [rsp - 0x20], xmm0
    2473: 0f 29 44 24 f0               	movaps	xmmword ptr [rsp - 0x10], xmm0
    2478: 0f 29 04 24                  	movaps	xmmword ptr [rsp], xmm0
    247c: 0f 29 44 24 10               	movaps	xmmword ptr [rsp + 0x10], xmm0
    2481: b8 03 00 00 00               	mov	eax, 0x3
    2486: 48 8d 0d 43 e1 ff ff         	lea	rcx, [rip - 0x1ebd]     # 0x5d0
    248d: 0f 1f 00                     	nop	dword ptr [rax]
    2490: 44 0f b6 44 08 fd            	movzx	r8d, byte ptr [rax + rcx - 0x3]
    2496: 46 0f b6 04 07               	movzx	r8d, byte ptr [rdi + r8]
    249b: 44 88 44 04 9d               	mov	byte ptr [rsp + rax - 0x63], r8b
    24a0: 44 0f b6 44 08 fe            	movzx	r8d, byte ptr [rax + rcx - 0x2]
    24a6: 46 0f b6 04 07               	movzx	r8d, byte ptr [rdi + r8]
    24ab: 44 88 44 04 9e               	mov	byte ptr [rsp + rax - 0x62], r8b
    24b0: 44 0f b6 44 08 ff            	movzx	r8d, byte ptr [rax + rcx - 0x1]
    24b6: 46 0f b6 04 07               	movzx	r8d, byte ptr [rdi + r8]
    24bb: 44 88 44 04 9f               	mov	byte ptr [rsp + rax - 0x61], r8b
    24c0: 44 0f b6 04 08               	movzx	r8d, byte ptr [rax + rcx]
    24c5: 46 0f b6 04 07               	movzx	r8d, byte ptr [rdi + r8]
    24ca: 44 88 44 04 a0               	mov	byte ptr [rsp + rax - 0x60], r8b
    24cf: 48 83 c0 04                  	add	rax, 0x4
    24d3: 48 83 f8 23                  	cmp	rax, 0x23
    24d7: 75 b7                        	jne	0x2490 <.text+0x120>
    24d9: 0f b6 05 10 e1 ff ff         	movzx	eax, byte ptr [rip - 0x1ef0] # 0x5f0
    24e0: 88 44 24 e0                  	mov	byte ptr [rsp - 0x20], al
    24e4: 0f b6 05 06 e1 ff ff         	movzx	eax, byte ptr [rip - 0x1efa] # 0x5f1
    24eb: 88 44 24 e1                  	mov	byte ptr [rsp - 0x1f], al
    24ef: 0f b6 05 fc e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f04] # 0x5f2
    24f6: 88 44 24 e2                  	mov	byte ptr [rsp - 0x1e], al
    24fa: 0f b6 05 f2 e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f0e] # 0x5f3
    2501: 88 44 24 e3                  	mov	byte ptr [rsp - 0x1d], al
    2505: 0f b6 05 e8 e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f18] # 0x5f4
    250c: 88 44 24 e4                  	mov	byte ptr [rsp - 0x1c], al
    2510: 0f b6 05 de e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f22] # 0x5f5
    2517: 88 44 24 e5                  	mov	byte ptr [rsp - 0x1b], al
    251b: 0f b6 05 d4 e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f2c] # 0x5f6
    2522: 88 44 24 e6                  	mov	byte ptr [rsp - 0x1a], al
    2526: 0f b6 05 ca e0 ff ff         	movzx	eax, byte ptr [rip - 0x1f36] # 0x5f7
    252d: 88 44 24 e7                  	mov	byte ptr [rsp - 0x19], al
    2531: 48 8b 02                     	mov	rax, qword ptr [rdx]
    2534: 48 89 44 24 f0               	mov	qword ptr [rsp - 0x10], rax
    2539: b8 01 00 00 00               	mov	eax, 0x1
    253e: b9 03 00 00 00               	mov	ecx, 0x3
    2543: 40 b7 6b                     	mov	dil, 0x6b
    2546: 66 2e 0f 1f 84 00 00 00 00 00	nop	word ptr cs:[rax + rax]
    2550: 44 8d 40 ff                  	lea	r8d, [rax - 0x1]
    2554: 44 8d 49 fd                  	lea	r9d, [rcx - 0x3]
    2558: 41 83 e1 0e                  	and	r9d, 0xe
    255c: 46 0f b6 0c 0e               	movzx	r9d, byte ptr [rsi + r9]
    2561: 41 83 e0 06                  	and	r8d, 0x6
    2565: 46 02 0c 02                  	add	r9b, byte ptr [rdx + r8]
    2569: 41 00 f9                     	add	r9b, dil
    256c: 41 80 c1 ef                  	add	r9b, -0x11
    2570: 44 88 8c 04 bf 0b 00 00      	mov	byte ptr [rsp + rax + 0xbbf], r9b
    2578: 48 3d 9f 0b 00 00            	cmp	rax, 0xb9f
    257e: 74 30                        	je	0x25b0 <.text+0x240>
    2580: 41 89 c8                     	mov	r8d, ecx
    2583: 41 83 e0 0f                  	and	r8d, 0xf
    2587: 46 0f b6 04 06               	movzx	r8d, byte ptr [rsi + r8]
    258c: 41 89 c1                     	mov	r9d, eax
    258f: 41 83 e1 07                  	and	r9d, 0x7
    2593: 46 02 04 0a                  	add	r8b, byte ptr [rdx + r9]
    2597: 41 00 f8                     	add	r8b, dil
    259a: 44 88 84 04 c0 0b 00 00      	mov	byte ptr [rsp + rax + 0xbc0], r8b
    25a2: 48 83 c0 02                  	add	rax, 0x2
    25a6: 48 83 c1 06                  	add	rcx, 0x6
    25aa: 40 80 c7 22                  	add	dil, 0x22
    25ae: eb a0                        	jmp	0x2550 <.text+0x1e0>
    25b0: b8 30 00 00 00               	mov	eax, 0x30
    25b5: 48 8d 0d 64 e0 ff ff         	lea	rcx, [rip - 0x1f9c]     # 0x620
    25bc: 0f 1f 40 00                  	nop	dword ptr [rax]
    25c0: 0f 28 84 04 90 0b 00 00      	movaps	xmm0, xmmword ptr [rsp + rax + 0xb90]
    25c8: 0f 28 8c 04 a0 0b 00 00      	movaps	xmm1, xmmword ptr [rsp + rax + 0xba0]
    25d0: 0f 28 94 04 b0 0b 00 00      	movaps	xmm2, xmmword ptr [rsp + rax + 0xbb0]
    25d8: 0f 28 9c 04 c0 0b 00 00      	movaps	xmm3, xmmword ptr [rsp + rax + 0xbc0]
    25e0: 0f 57 44 08 d0               	xorps	xmm0, xmmword ptr [rax + rcx - 0x30]
    25e5: 0f 57 4c 08 e0               	xorps	xmm1, xmmword ptr [rax + rcx - 0x20]
    25ea: 0f 29 44 04 f0               	movaps	xmmword ptr [rsp + rax - 0x10], xmm0
    25ef: 0f 29 0c 04                  	movaps	xmmword ptr [rsp + rax], xmm1
    25f3: 0f 57 54 08 f0               	xorps	xmm2, xmmword ptr [rax + rcx - 0x10]
    25f8: 0f 57 1c 08                  	xorps	xmm3, xmmword ptr [rax + rcx]
    25fc: 0f 29 54 04 10               	movaps	xmmword ptr [rsp + rax + 0x10], xmm2
    2601: 0f 29 5c 04 20               	movaps	xmmword ptr [rsp + rax + 0x20], xmm3
    2606: 48 83 c0 40                  	add	rax, 0x40
    260a: 48 3d b0 0b 00 00            	cmp	rax, 0xbb0
    2610: 75 ae                        	jne	0x25c0 <.text+0x250>
    2612: f3 0f 7e 84 24 40 17 00 00   	movq	xmm0, qword ptr [rsp + 0x1740]
    261b: 48 b8 0e 64 6f 83 51 9a c5 4a	movabs	rax, 0x4ac59a51836f640e
    2625: 66 48 0f 6e c8               	movq	xmm1, rax
    262a: 66 0f ef c8                  	pxor	xmm1, xmm0
    262e: f3 0f 7e 84 24 48 17 00 00   	movq	xmm0, qword ptr [rsp + 0x1748]
    2637: 48 b8 da 5c 12 04 85 30 7b 40	movabs	rax, 0x407b308504125cda
    2641: 66 48 0f 6e d0               	movq	xmm2, rax
    2646: 66 0f ef d0                  	pxor	xmm2, xmm0
    264a: 66 0f 6c ca                  	punpcklqdq	xmm1, xmm2      # xmm1 = xmm1[0],xmm2[0]
    264e: 66 0f 7f 8c 24 a0 0b 00 00   	movdqa	xmmword ptr [rsp + 0xba0], xmm1
    2657: 48 b8 1e 77 63 90 62 de d5 5a	movabs	rax, 0x5ad5de629063771e
    2661: 48 33 84 24 50 17 00 00      	xor	rax, qword ptr [rsp + 0x1750]
    2669: 48 89 84 24 b0 0b 00 00      	mov	qword ptr [rsp + 0xbb0], rax
    2671: 0f b6 84 24 58 17 00 00      	movzx	eax, byte ptr [rsp + 0x1758]
    2679: 0f b6 8c 24 59 17 00 00      	movzx	ecx, byte ptr [rsp + 0x1759]
    2681: 34 e1                        	xor	al, -0x1f
    2683: 88 84 24 b8 0b 00 00         	mov	byte ptr [rsp + 0xbb8], al
    268a: 80 f1 6c                     	xor	cl, 0x6c
    268d: 88 8c 24 b9 0b 00 00         	mov	byte ptr [rsp + 0xbb9], cl
    2694: 0f b6 84 24 5a 17 00 00      	movzx	eax, byte ptr [rsp + 0x175a]
    269c: 34 24                        	xor	al, 0x24
    269e: 88 84 24 ba 0b 00 00         	mov	byte ptr [rsp + 0xbba], al
    26a5: 0f b6 84 24 5b 17 00 00      	movzx	eax, byte ptr [rsp + 0x175b]
    26ad: 34 15                        	xor	al, 0x15
    26af: 88 84 24 bb 0b 00 00         	mov	byte ptr [rsp + 0xbbb], al
    26b6: 0f b6 84 24 5c 17 00 00      	movzx	eax, byte ptr [rsp + 0x175c]
    26be: 34 96                        	xor	al, -0x6a
    26c0: 88 84 24 bc 0b 00 00         	mov	byte ptr [rsp + 0xbbc], al
    26c7: 0f b6 84 24 5d 17 00 00      	movzx	eax, byte ptr [rsp + 0x175d]
    26cf: 34 40                        	xor	al, 0x40
    26d1: 88 84 24 bd 0b 00 00         	mov	byte ptr [rsp + 0xbbd], al
    26d8: 0f b6 84 24 5e 17 00 00      	movzx	eax, byte ptr [rsp + 0x175e]
    26e0: 34 8b                        	xor	al, -0x75
    26e2: 88 84 24 be 0b 00 00         	mov	byte ptr [rsp + 0xbbe], al
    26e9: 66 0f ef c0                  	pxor	xmm0, xmm0
    26ed: 66 0f 7f 44 24 90            	movdqa	xmmword ptr [rsp - 0x70], xmm0
    26f3: 66 0f 7f 44 24 80            	movdqa	xmmword ptr [rsp - 0x80], xmm0
    26f9: 31 ff                        	xor	edi, edi
    26fb: ba 07 00 00 00               	mov	edx, 0x7
    2700: 48 8d 05 99 de ff ff         	lea	rax, [rip - 0x2167]     # 0x5a0
    2707: 66 0f 1f 84 00 00 00 00 00   	nop	word ptr [rax + rax]
    2710: 41 89 f9                     	mov	r9d, edi
    2713: 46 0f b6 44 0c 20            	movzx	r8d, byte ptr [rsp + r9 + 0x20]
    2719: 41 ff c8                     	dec	r8d
    271c: 41 83 f8 0b                  	cmp	r8d, 0xb
    2720: 0f 87 bb 00 00 00            	ja	0x27e1 <.text+0x471>
    2726: 8d 4f 01                     	lea	ecx, [rdi + 0x1]
    2729: 0f b6 74 0c 20               	movzx	esi, byte ptr [rsp + rcx + 0x20]
    272e: 83 c7 02                     	add	edi, 0x2
    2731: 0f b6 4c 3c 20               	movzx	ecx, byte ptr [rsp + rdi + 0x20]
    2736: 42 8b 7c 0c 23               	mov	edi, dword ptr [rsp + r9 + 0x23]
    273b: 4e 63 04 80                  	movsxd	r8, dword ptr [rax + 4*r8]
    273f: 49 01 c0                     	add	r8, rax
    2742: 41 ff e0                     	jmp	r8
    2745: 83 e6 07                     	and	esi, 0x7
    2748: 89 7c b4 80                  	mov	dword ptr [rsp + 4*rsi - 0x80], edi
    274c: e9 7f 00 00 00               	jmp	0x27d0 <.text+0x460>
    2751: 83 e1 7f                     	and	ecx, 0x7f
    2754: 8b 4c 0c a0                  	mov	ecx, dword ptr [rsp + rcx - 0x60]
    2758: eb 17                        	jmp	0x2771 <.text+0x401>
    275a: 83 e1 07                     	and	ecx, 0x7
    275d: 8b 4c 8c 80                  	mov	ecx, dword ptr [rsp + 4*rcx - 0x80]
    2761: 83 e6 7f                     	and	esi, 0x7f
    2764: 89 4c 34 a0                  	mov	dword ptr [rsp + rsi - 0x60], ecx
    2768: eb 66                        	jmp	0x27d0 <.text+0x460>
    276a: 83 e1 07                     	and	ecx, 0x7
    276d: 8b 4c 8c 80                  	mov	ecx, dword ptr [rsp + 4*rcx - 0x80]
    2771: 83 e6 07                     	and	esi, 0x7
    2774: 89 4c b4 80                  	mov	dword ptr [rsp + 4*rsi - 0x80], ecx
    2778: eb 56                        	jmp	0x27d0 <.text+0x460>
    277a: 83 e1 07                     	and	ecx, 0x7
    277d: 8b 4c 8c 80                  	mov	ecx, dword ptr [rsp + 4*rcx - 0x80]
    2781: 83 e6 07                     	and	esi, 0x7
    2784: 01 4c b4 80                  	add	dword ptr [rsp + 4*rsi - 0x80], ecx
    2788: eb 46                        	jmp	0x27d0 <.text+0x460>
    278a: 83 e1 07                     	and	ecx, 0x7
    278d: 8b 4c 8c 80                  	mov	ecx, dword ptr [rsp + 4*rcx - 0x80]
    2791: 83 e6 07                     	and	esi, 0x7
    2794: 31 4c b4 80                  	xor	dword ptr [rsp + 4*rsi - 0x80], ecx
    2798: eb 36                        	jmp	0x27d0 <.text+0x460>
    279a: 83 e6 07                     	and	esi, 0x7
    279d: d3 44 b4 80                  	rol	dword ptr [rsp + 4*rsi - 0x80], cl
    27a1: eb 2d                        	jmp	0x27d0 <.text+0x460>
    27a3: 83 e6 07                     	and	esi, 0x7
    27a6: d3 4c b4 80                  	ror	dword ptr [rsp + 4*rsi - 0x80], cl
    27aa: eb 24                        	jmp	0x27d0 <.text+0x460>
    27ac: 83 e6 07                     	and	esi, 0x7
    27af: 83 7c b4 80 00               	cmp	dword ptr [rsp + 4*rsi - 0x80], 0x0
    27b4: 74 1a                        	je	0x27d0 <.text+0x460>
    27b6: 89 fa                        	mov	edx, edi
    27b8: eb 16                        	jmp	0x27d0 <.text+0x460>
    27ba: 83 e6 07                     	and	esi, 0x7
    27bd: 8b 7c b4 80                  	mov	edi, dword ptr [rsp + 4*rsi - 0x80]
    27c1: d3 c7                        	rol	edi, cl
    27c3: 81 f7 5a 5a 5a 5a            	xor	edi, 0x5a5a5a5a
    27c9: 89 7c b4 80                  	mov	dword ptr [rsp + 4*rsi - 0x80], edi
    27cd: 0f 1f 00                     	nop	dword ptr [rax]
    27d0: 89 d7                        	mov	edi, edx
    27d2: 8d 57 07                     	lea	edx, [rdi + 0x7]
    27d5: 81 fa a0 0b 00 00            	cmp	edx, 0xba0
    27db: 0f 82 2f ff ff ff            	jb	0x2710 <.text+0x3a0>
    27e1: 31 d2                        	xor	edx, edx
    27e3: b8 03 00 00 00               	mov	eax, 0x3
    27e8: 48 8d 0d 11 de ff ff         	lea	rcx, [rip - 0x21ef]     # 0x600
    27ef: 90                           	nop
    27f0: 0f b6 74 08 fd               	movzx	esi, byte ptr [rax + rcx - 0x3]
    27f5: 40 32 74 04 9d               	xor	sil, byte ptr [rsp + rax - 0x63]
    27fa: 40 0f b6 f6                  	movzx	esi, sil
    27fe: 09 d6                        	or	esi, edx
    2800: 0f b6 54 08 fe               	movzx	edx, byte ptr [rax + rcx - 0x2]
    2805: 32 54 04 9e                  	xor	dl, byte ptr [rsp + rax - 0x62]
    2809: 0f b6 d2                     	movzx	edx, dl
    280c: 0f b6 7c 08 ff               	movzx	edi, byte ptr [rax + rcx - 0x1]
    2811: 40 32 7c 04 9f               	xor	dil, byte ptr [rsp + rax - 0x61]
    2816: 40 0f b6 ff                  	movzx	edi, dil
    281a: 09 d7                        	or	edi, edx
    281c: 09 f7                        	or	edi, esi
    281e: 0f b6 14 08                  	movzx	edx, byte ptr [rax + rcx]
    2822: 32 54 04 a0                  	xor	dl, byte ptr [rsp + rax - 0x60]
    2826: 0f b6 d2                     	movzx	edx, dl
    2829: 09 fa                        	or	edx, edi
    282b: 48 83 c0 04                  	add	rax, 0x4
    282f: 48 83 f8 23                  	cmp	rax, 0x23
    2833: 75 bb                        	jne	0x27f0 <.text+0x480>
    2835: 31 c0                        	xor	eax, eax
    2837: 85 d2                        	test	edx, edx
    2839: 0f 94 c0                     	sete	al
    283c: 48 81 c4 68 17 00 00         	add	rsp, 0x1768
    2843: c3                           	ret
    2844: cc                           	int3
    2845: cc                           	int3
    2846: cc                           	int3
    2847: cc                           	int3
    2848: cc                           	int3
    2849: cc                           	int3
    284a: cc                           	int3
    284b: cc                           	int3
    284c: cc                           	int3
    284d: cc                           	int3
    284e: cc                           	int3
    284f: cc                           	int3

0000000000002850 <Java_com_echopass_core_NativeBridge_nativeVerify>:
    2850: 31 c0                        	xor	eax, eax
    2852: c3                           	ret
    2853: 66 66 66 66 2e 0f 1f 84 00 00 00 00 00       	nop	word ptr cs:[rax + rax]

0000000000002860 <JNI_OnLoad>:
    2860: 41 56                        	push	r14
    2862: 53                           	push	rbx
    2863: 50                           	push	rax
    2864: 48 c7 04 24 00 00 00 00      	mov	qword ptr [rsp], 0x0
    286c: 48 8b 07                     	mov	rax, qword ptr [rdi]
    286f: 48 89 e6                     	mov	rsi, rsp
    2872: ba 06 00 01 00               	mov	edx, 0x10006
    2877: ff 50 30                     	call	qword ptr [rax + 0x30]
    287a: bb ff ff ff ff               	mov	ebx, 0xffffffff
    287f: 85 c0                        	test	eax, eax
    2881: 74 0a                        	je	0x288d <JNI_OnLoad+0x2d>
    2883: 89 d8                        	mov	eax, ebx
    2885: 48 83 c4 08                  	add	rsp, 0x8
    2889: 5b                           	pop	rbx
    288a: 41 5e                        	pop	r14
    288c: c3                           	ret
    288d: 48 8b 3c 24                  	mov	rdi, qword ptr [rsp]
    2891: 48 8b 07                     	mov	rax, qword ptr [rdi]
    2894: 48 8d 35 4d e9 ff ff         	lea	rsi, [rip - 0x16b3]     # 0x11e8
    289b: ff 50 30                     	call	qword ptr [rax + 0x30]
    289e: 48 85 c0                     	test	rax, rax
    28a1: 74 e0                        	je	0x2883 <JNI_OnLoad+0x23>
    28a3: 49 89 c6                     	mov	r14, rax
    28a6: 48 8b 3c 24                  	mov	rdi, qword ptr [rsp]
    28aa: 48 8b 07                     	mov	rax, qword ptr [rdi]
    28ad: 48 8d 15 4c 13 00 00         	lea	rdx, [rip + 0x134c]     # 0x3c00
    28b4: 4c 89 f6                     	mov	rsi, r14
    28b7: b9 01 00 00 00               	mov	ecx, 0x1
    28bc: ff 90 b8 06 00 00            	call	qword ptr [rax + 0x6b8]
    28c2: 85 c0                        	test	eax, eax
    28c4: 75 bd                        	jne	0x2883 <JNI_OnLoad+0x23>
    28c6: 48 8b 3c 24                  	mov	rdi, qword ptr [rsp]
    28ca: 48 8b 07                     	mov	rax, qword ptr [rdi]
    28cd: 4c 89 f6                     	mov	rsi, r14
    28d0: ff 90 b8 00 00 00            	call	qword ptr [rax + 0xb8]
    28d6: bb 06 00 01 00               	mov	ebx, 0x10006
    28db: eb a6                        	jmp	0x2883 <JNI_OnLoad+0x23>
    28dd: 0f 1f 00                     	nop	dword ptr [rax]
    28e0: 55                           	push	rbp
    28e1: 41 57                        	push	r15
    28e3: 41 56                        	push	r14
    28e5: 41 55                        	push	r13
    28e7: 41 54                        	push	r12
    28e9: 53                           	push	rbx
    28ea: 48 83 ec 38                  	sub	rsp, 0x38
    28ee: 31 ed                        	xor	ebp, ebp
    28f0: 48 85 d2                     	test	rdx, rdx
    28f3: 0f 84 90 02 00 00            	je	0x2b89 <JNI_OnLoad+0x329>
    28f9: 48 89 cb                     	mov	rbx, rcx
    28fc: 48 85 c9                     	test	rcx, rcx
    28ff: 0f 84 84 02 00 00            	je	0x2b89 <JNI_OnLoad+0x329>
    2905: 49 89 d7                     	mov	r15, rdx
    2908: 49 89 fe                     	mov	r14, rdi
    290b: 48 8b 07                     	mov	rax, qword ptr [rdi]
    290e: 48 89 d6                     	mov	rsi, rdx
    2911: ff 90 58 05 00 00            	call	qword ptr [rax + 0x558]
    2917: 89 c5                        	mov	ebp, eax
    2919: 49 8b 06                     	mov	rax, qword ptr [r14]
    291c: 4c 89 f7                     	mov	rdi, r14
    291f: 48 89 de                     	mov	rsi, rbx
    2922: ff 90 58 05 00 00            	call	qword ptr [rax + 0x558]
    2928: 83 f8 10                     	cmp	eax, 0x10
    292b: 0f 85 9e 01 00 00            	jne	0x2acf <JNI_OnLoad+0x26f>
    2931: 49 8b 06                     	mov	rax, qword ptr [r14]
    2934: 4c 89 f7                     	mov	rdi, r14
    2937: 4c 89 fe                     	mov	rsi, r15
    293a: 31 d2                        	xor	edx, edx
    293c: ff 90 c0 05 00 00            	call	qword ptr [rax + 0x5c0]
    2942: 49 89 c5                     	mov	r13, rax
    2945: 49 8b 06                     	mov	rax, qword ptr [r14]
    2948: 4c 89 f7                     	mov	rdi, r14
    294b: 48 89 de                     	mov	rsi, rbx
    294e: 31 d2                        	xor	edx, edx
    2950: ff 90 c0 05 00 00            	call	qword ptr [rax + 0x5c0]
    2956: 49 89 c4                     	mov	r12, rax
    2959: 4d 85 ed                     	test	r13, r13
    295c: 0f 84 90 01 00 00            	je	0x2af2 <JNI_OnLoad+0x292>
    2962: 4d 85 e4                     	test	r12, r12
    2965: 0f 84 87 01 00 00            	je	0x2af2 <JNI_OnLoad+0x292>
    296b: 4c 89 ef                     	mov	rdi, r13
    296e: 89 ee                        	mov	esi, ebp
    2970: e8 6b fa ff ff               	call	0x23e0 <.text+0x70>
    2975: 85 c0                        	test	eax, eax
    2977: 0f 84 7e 01 00 00            	je	0x2afb <JNI_OnLoad+0x29b>
    297d: 48 83 3d 6b 24 00 00 00      	cmp	qword ptr [rip + 0x246b], 0x0 # 0x4df0
    2985: 75 41                        	jne	0x29c8 <JNI_OnLoad+0x168>
    2987: 49 8b 06                     	mov	rax, qword ptr [r14]
    298a: 48 8d 35 85 e8 ff ff         	lea	rsi, [rip - 0x177b]     # 0x1216
    2991: 4c 89 f7                     	mov	rdi, r14
    2994: ff 50 30                     	call	qword ptr [rax + 0x30]
    2997: 48 85 c0                     	test	rax, rax
    299a: 0f 84 9a 01 00 00            	je	0x2b3a <JNI_OnLoad+0x2da>
    29a0: 48 89 c5                     	mov	rbp, rax
    29a3: 49 8b 06                     	mov	rax, qword ptr [r14]
    29a6: 4c 89 f7                     	mov	rdi, r14
    29a9: 48 89 ee                     	mov	rsi, rbp
    29ac: ff 90 a8 00 00 00            	call	qword ptr [rax + 0xa8]
    29b2: 48 89 05 37 24 00 00         	mov	qword ptr [rip + 0x2437], rax # 0x4df0
    29b9: 49 8b 06                     	mov	rax, qword ptr [r14]
    29bc: 4c 89 f7                     	mov	rdi, r14
    29bf: 48 89 ee                     	mov	rsi, rbp
    29c2: ff 90 b8 00 00 00            	call	qword ptr [rax + 0xb8]
    29c8: 48 8b 15 29 24 00 00         	mov	rdx, qword ptr [rip + 0x2429] # 0x4df8
    29cf: 48 85 d2                     	test	rdx, rdx
    29d2: 75 34                        	jne	0x2a08 <JNI_OnLoad+0x1a8>
    29d4: 49 8b 06                     	mov	rax, qword ptr [r14]
    29d7: 48 8b 35 12 24 00 00         	mov	rsi, qword ptr [rip + 0x2412] # 0x4df0
    29de: 48 8d 15 4c e8 ff ff         	lea	rdx, [rip - 0x17b4]     # 0x1231
    29e5: 48 8d 0d d3 e7 ff ff         	lea	rcx, [rip - 0x182d]     # 0x11bf
    29ec: 4c 89 f7                     	mov	rdi, r14
    29ef: ff 90 88 03 00 00            	call	qword ptr [rax + 0x388]
    29f5: 48 89 c2                     	mov	rdx, rax
    29f8: 48 89 05 f9 23 00 00         	mov	qword ptr [rip + 0x23f9], rax # 0x4df8
    29ff: 48 85 c0                     	test	rax, rax
    2a02: 0f 84 26 01 00 00            	je	0x2b2e <JNI_OnLoad+0x2ce>
    2a08: 49 8b 0e                     	mov	rcx, qword ptr [r14]
    2a0b: 48 8b 35 de 23 00 00         	mov	rsi, qword ptr [rip + 0x23de] # 0x4df0
    2a12: 4c 89 f7                     	mov	rdi, r14
    2a15: 31 c0                        	xor	eax, eax
    2a17: ff 91 90 03 00 00            	call	qword ptr [rcx + 0x390]
    2a1d: 48 85 c0                     	test	rax, rax
    2a20: 0f 84 14 01 00 00            	je	0x2b3a <JNI_OnLoad+0x2da>
    2a26: 48 89 c5                     	mov	rbp, rax
    2a29: 49 8b 06                     	mov	rax, qword ptr [r14]
    2a2c: 4c 89 f7                     	mov	rdi, r14
    2a2f: 48 89 ee                     	mov	rsi, rbp
    2a32: ff 90 58 05 00 00            	call	qword ptr [rax + 0x558]
    2a38: 83 f8 08                     	cmp	eax, 0x8
    2a3b: 0f 85 dc 00 00 00            	jne	0x2b1d <JNI_OnLoad+0x2bd>
    2a41: 49 8b 06                     	mov	rax, qword ptr [r14]
    2a44: 4c 89 f7                     	mov	rdi, r14
    2a47: 48 89 ee                     	mov	rsi, rbp
    2a4a: 31 d2                        	xor	edx, edx
    2a4c: ff 90 c0 05 00 00            	call	qword ptr [rax + 0x5c0]
    2a52: 48 85 c0                     	test	rax, rax
    2a55: 0f 84 c2 00 00 00            	je	0x2b1d <JNI_OnLoad+0x2bd>
    2a5b: 48 8b 08                     	mov	rcx, qword ptr [rax]
    2a5e: 48 89 4c 24 08               	mov	qword ptr [rsp + 0x8], rcx
    2a63: 4d 8b 06                     	mov	r8, qword ptr [r14]
    2a66: 4c 89 f7                     	mov	rdi, r14
    2a69: 48 89 ee                     	mov	rsi, rbp
    2a6c: 48 89 c2                     	mov	rdx, rax
    2a6f: b9 02 00 00 00               	mov	ecx, 0x2
    2a74: 41 ff 90 00 06 00 00         	call	qword ptr [r8 + 0x600]
    2a7b: 49 8b 06                     	mov	rax, qword ptr [r14]
    2a7e: 4c 89 f7                     	mov	rdi, r14
    2a81: 48 89 ee                     	mov	rsi, rbp
    2a84: ff 90 b8 00 00 00            	call	qword ptr [rax + 0xb8]
    2a8a: 41 0f 10 45 06               	movups	xmm0, xmmword ptr [r13 + 0x6]
    2a8f: 41 0f 10 4d 16               	movups	xmm1, xmmword ptr [r13 + 0x16]
    2a94: 0f 29 4c 24 20               	movaps	xmmword ptr [rsp + 0x20], xmm1
    2a99: 0f 29 44 24 10               	movaps	xmmword ptr [rsp + 0x10], xmm0
    2a9e: 48 8d 7c 24 10               	lea	rdi, [rsp + 0x10]
    2aa3: 48 8d 54 24 08               	lea	rdx, [rsp + 0x8]
    2aa8: 4c 89 e6                     	mov	rsi, r12
    2aab: e8 a0 f9 ff ff               	call	0x2450 <.text+0xe0>
    2ab0: 31 ed                        	xor	ebp, ebp
    2ab2: 85 c0                        	test	eax, eax
    2ab4: 40 0f 95 c5                  	setne	bpl
    2ab8: 48 8d 35 7d e7 ff ff         	lea	rsi, [rip - 0x1883]     # 0x123c
    2abf: 48 8d 15 9b e7 ff ff         	lea	rdx, [rip - 0x1865]     # 0x1261
    2ac6: bf 04 00 00 00               	mov	edi, 0x4
    2acb: 89 e9                        	mov	ecx, ebp
    2acd: eb 45                        	jmp	0x2b14 <JNI_OnLoad+0x2b4>
    2acf: 48 8d 35 66 e7 ff ff         	lea	rsi, [rip - 0x189a]     # 0x123c
    2ad6: 48 8d 15 f4 e6 ff ff         	lea	rdx, [rip - 0x190c]     # 0x11d1
    2add: 31 ed                        	xor	ebp, ebp
    2adf: bf 04 00 00 00               	mov	edi, 0x4
    2ae4: 89 c1                        	mov	ecx, eax
    2ae6: 31 c0                        	xor	eax, eax
    2ae8: e8 f3 00 00 00               	call	0x2be0 <__android_log_print@plt>
    2aed: e9 97 00 00 00               	jmp	0x2b89 <JNI_OnLoad+0x329>
    2af2: 31 ed                        	xor	ebp, ebp
    2af4: 4d 85 ed                     	test	r13, r13
    2af7: 75 5d                        	jne	0x2b56 <JNI_OnLoad+0x2f6>
    2af9: eb 72                        	jmp	0x2b6d <JNI_OnLoad+0x30d>
    2afb: 40 0f b6 cd                  	movzx	ecx, bpl
    2aff: 48 8d 35 36 e7 ff ff         	lea	rsi, [rip - 0x18ca]     # 0x123c
    2b06: 48 8d 15 66 e7 ff ff         	lea	rdx, [rip - 0x189a]     # 0x1273
    2b0d: 31 ed                        	xor	ebp, ebp
    2b0f: bf 04 00 00 00               	mov	edi, 0x4
    2b14: 31 c0                        	xor	eax, eax
    2b16: e8 c5 00 00 00               	call	0x2be0 <__android_log_print@plt>
    2b1b: eb 39                        	jmp	0x2b56 <JNI_OnLoad+0x2f6>
    2b1d: 49 8b 06                     	mov	rax, qword ptr [r14]
    2b20: 4c 89 f7                     	mov	rdi, r14
    2b23: 48 89 ee                     	mov	rsi, rbp
    2b26: ff 90 b8 00 00 00            	call	qword ptr [rax + 0xb8]
    2b2c: eb 0c                        	jmp	0x2b3a <JNI_OnLoad+0x2da>
    2b2e: 49 8b 06                     	mov	rax, qword ptr [r14]
    2b31: 4c 89 f7                     	mov	rdi, r14
    2b34: ff 90 88 00 00 00            	call	qword ptr [rax + 0x88]
    2b3a: 48 8d 35 fb e6 ff ff         	lea	rsi, [rip - 0x1905]     # 0x123c
    2b41: 48 8d 15 fe e6 ff ff         	lea	rdx, [rip - 0x1902]     # 0x1246
    2b48: 31 ed                        	xor	ebp, ebp
    2b4a: bf 04 00 00 00               	mov	edi, 0x4
    2b4f: 31 c0                        	xor	eax, eax
    2b51: e8 8a 00 00 00               	call	0x2be0 <__android_log_print@plt>
    2b56: 49 8b 06                     	mov	rax, qword ptr [r14]
    2b59: 4c 89 f7                     	mov	rdi, r14
    2b5c: 4c 89 fe                     	mov	rsi, r15
    2b5f: 4c 89 ea                     	mov	rdx, r13
    2b62: b9 02 00 00 00               	mov	ecx, 0x2
    2b67: ff 90 00 06 00 00            	call	qword ptr [rax + 0x600]
    2b6d: 4d 85 e4                     	test	r12, r12
    2b70: 74 17                        	je	0x2b89 <JNI_OnLoad+0x329>
    2b72: 49 8b 06                     	mov	rax, qword ptr [r14]
    2b75: 4c 89 f7                     	mov	rdi, r14
    2b78: 48 89 de                     	mov	rsi, rbx
    2b7b: 4c 89 e2                     	mov	rdx, r12
    2b7e: b9 02 00 00 00               	mov	ecx, 0x2
    2b83: ff 90 00 06 00 00            	call	qword ptr [rax + 0x600]
    2b89: 89 e8                        	mov	eax, ebp
    2b8b: 48 83 c4 38                  	add	rsp, 0x38
    2b8f: 5b                           	pop	rbx
    2b90: 41 5c                        	pop	r12
    2b92: 41 5d                        	pop	r13
    2b94: 41 5e                        	pop	r14
    2b96: 41 5f                        	pop	r15
    2b98: 5d                           	pop	rbp
    2b99: c3                           	ret
    2b9a: cc                           	int3
    2b9b: cc                           	int3

Disassembly of section .plt:

0000000000002ba0 <.plt>:
    2ba0: ff 35 1a 12 00 00            	push	qword ptr [rip + 0x121a] # 0x3dc0
    2ba6: ff 25 1c 12 00 00            	jmp	qword ptr [rip + 0x121c] # 0x3dc8
    2bac: 0f 1f 40 00                  	nop	dword ptr [rax]

0000000000002bb0 <__cxa_finalize@plt>:
    2bb0: ff 25 1a 12 00 00            	jmp	qword ptr [rip + 0x121a] # 0x3dd0
    2bb6: 68 00 00 00 00               	push	0x0
    2bbb: e9 e0 ff ff ff               	jmp	0x2ba0 <.plt>

0000000000002bc0 <__cxa_atexit@plt>:
    2bc0: ff 25 12 12 00 00            	jmp	qword ptr [rip + 0x1212] # 0x3dd8
    2bc6: 68 01 00 00 00               	push	0x1
    2bcb: e9 d0 ff ff ff               	jmp	0x2ba0 <.plt>

0000000000002bd0 <__register_atfork@plt>:
    2bd0: ff 25 0a 12 00 00            	jmp	qword ptr [rip + 0x120a] # 0x3de0
    2bd6: 68 02 00 00 00               	push	0x2
    2bdb: e9 c0 ff ff ff               	jmp	0x2ba0 <.plt>

0000000000002be0 <__android_log_print@plt>:
    2be0: ff 25 02 12 00 00            	jmp	qword ptr [rip + 0x1202] # 0x3de8
    2be6: 68 03 00 00 00               	push	0x3
    2beb: e9 b0 ff ff ff               	jmp	0x2ba0 <.plt>
