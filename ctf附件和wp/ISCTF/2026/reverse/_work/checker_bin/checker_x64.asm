
checker_bin/x86_64_libflagChecker.so:	file format elf64-x86-64

Disassembly of section .text:

0000000000000ab0 <.text>:
     ab0: 48 8d 3d f9 4b 00 00         	lea	rdi, [rip + 0x4bf9]     # 0x56b0
     ab7: e9 24 0b 00 00               	jmp	0x15e0 <__cxa_finalize@plt>
     abc: cc                           	int3
     abd: cc                           	int3
     abe: cc                           	int3
     abf: cc                           	int3
     ac0: c3                           	ret
     ac1: cc                           	int3
     ac2: cc                           	int3
     ac3: cc                           	int3
     ac4: cc                           	int3
     ac5: cc                           	int3
     ac6: cc                           	int3
     ac7: cc                           	int3
     ac8: cc                           	int3
     ac9: cc                           	int3
     aca: cc                           	int3
     acb: cc                           	int3
     acc: cc                           	int3
     acd: cc                           	int3
     ace: cc                           	int3
     acf: cc                           	int3
     ad0: e9 eb ff ff ff               	jmp	0xac0 <.text+0x10>
     ad5: cc                           	int3
     ad6: cc                           	int3
     ad7: cc                           	int3
     ad8: cc                           	int3
     ad9: cc                           	int3
     ada: cc                           	int3
     adb: cc                           	int3
     adc: cc                           	int3
     add: cc                           	int3
     ade: cc                           	int3
     adf: cc                           	int3
     ae0: 48 85 ff                     	test	rdi, rdi
     ae3: 0f 94 c0                     	sete	al
     ae6: 48 85 f6                     	test	rsi, rsi
     ae9: 0f 95 c1                     	setne	cl
     aec: 84 c8                        	test	al, cl
     aee: 75 33                        	jne	0xb23 <.text+0x73>
     af0: 48 b9 ab aa aa aa aa aa aa aa	movabs	rcx, -0x5555555555555555
     afa: 48 89 f0                     	mov	rax, rsi
     afd: 48 f7 e1                     	mul	rcx
     b00: 48 d1 ea                     	shr	rdx
     b03: 49 b8 55 55 55 55 55 55 55 55	movabs	r8, 0x5555555555555555
     b0d: 31 c9                        	xor	ecx, ecx
     b0f: 4c 39 c0                     	cmp	rax, r8
     b12: 0f 97 c1                     	seta	cl
     b15: 48 01 d1                     	add	rcx, rdx
     b18: 48 89 c8                     	mov	rax, rcx
     b1b: 48 c1 e8 3e                  	shr	rax, 0x3e
     b1f: a8 01                        	test	al, 0x1
     b21: 74 03                        	je	0xb26 <.text+0x76>
     b23: 31 c0                        	xor	eax, eax
     b25: c3                           	ret
     b26: 55                           	push	rbp
     b27: 48 89 e5                     	mov	rbp, rsp
     b2a: 41 56                        	push	r14
     b2c: 53                           	push	rbx
     b2d: 48 89 fb                     	mov	rbx, rdi
     b30: 49 89 f6                     	mov	r14, rsi
     b33: 48 8d 3c 8d 01 00 00 00      	lea	rdi, [4*rcx + 0x1]
     b3b: e8 c0 0a 00 00               	call	0x1600 <malloc@plt>
     b40: 48 85 c0                     	test	rax, rax
     b43: 0f 84 ef 00 00 00            	je	0xc38 <.text+0x188>
     b49: 4d 85 f6                     	test	r14, r14
     b4c: 0f 84 ea 00 00 00            	je	0xc3c <.text+0x18c>
     b52: 4c 89 f2                     	mov	rdx, r14
     b55: 48 89 de                     	mov	rsi, rbx
     b58: 31 c9                        	xor	ecx, ecx
     b5a: 48 8d 3d df fc ff ff         	lea	rdi, [rip - 0x321]      # 0x840
     b61: 45 31 c0                     	xor	r8d, r8d
     b64: eb 1b                        	jmp	0xb81 <.text+0xd1>
     b66: 66 2e 0f 1f 84 00 00 00 00 00	nop	word ptr cs:[rax + rax]
     b70: 88 5c 08 03                  	mov	byte ptr [rax + rcx + 0x3], bl
     b74: 48 83 c1 04                  	add	rcx, 0x4
     b78: 49 39 d0                     	cmp	r8, rdx
     b7b: 0f 83 bd 00 00 00            	jae	0xc3e <.text+0x18e>
     b81: 49 89 d2                     	mov	r10, rdx
     b84: 4d 29 c2                     	sub	r10, r8
     b87: 46 0f b6 0c 06               	movzx	r9d, byte ptr [rsi + r8]
     b8c: 41 c1 e1 10                  	shl	r9d, 0x10
     b90: 49 83 fa 02                  	cmp	r10, 0x2
     b94: 72 2a                        	jb	0xbc0 <.text+0x110>
     b96: 46 0f b6 5c 06 01            	movzx	r11d, byte ptr [rsi + r8 + 0x1]
     b9c: 41 c1 e3 08                  	shl	r11d, 0x8
     ba0: 45 09 d9                     	or	r9d, r11d
     ba3: 49 83 fa 02                  	cmp	r10, 0x2
     ba7: 75 27                        	jne	0xbd0 <.text+0x120>
     ba9: 49 83 c0 02                  	add	r8, 0x2
     bad: 45 31 db                     	xor	r11d, r11d
     bb0: eb 2e                        	jmp	0xbe0 <.text+0x130>
     bb2: 66 66 66 66 66 2e 0f 1f 84 00 00 00 00 00    	nop	word ptr cs:[rax + rax]
     bc0: 49 ff c0                     	inc	r8
     bc3: 45 31 db                     	xor	r11d, r11d
     bc6: eb 18                        	jmp	0xbe0 <.text+0x130>
     bc8: 0f 1f 84 00 00 00 00 00      	nop	dword ptr [rax + rax]
     bd0: 46 0f b6 5c 06 02            	movzx	r11d, byte ptr [rsi + r8 + 0x2]
     bd6: 49 83 c0 03                  	add	r8, 0x3
     bda: 45 09 d9                     	or	r9d, r11d
     bdd: 41 b3 01                     	mov	r11b, 0x1
     be0: 44 89 cb                     	mov	ebx, r9d
     be3: c1 eb 12                     	shr	ebx, 0x12
     be6: 45 89 ce                     	mov	r14d, r9d
     be9: 41 c1 ee 0c                  	shr	r14d, 0xc
     bed: 41 83 e6 3f                  	and	r14d, 0x3f
     bf1: 0f b6 1c 3b                  	movzx	ebx, byte ptr [rbx + rdi]
     bf5: 88 1c 08                     	mov	byte ptr [rax + rcx], bl
     bf8: 41 0f b6 1c 3e               	movzx	ebx, byte ptr [r14 + rdi]
     bfd: 88 5c 08 01                  	mov	byte ptr [rax + rcx + 0x1], bl
     c01: b3 3d                        	mov	bl, 0x3d
     c03: 41 b6 3d                     	mov	r14b, 0x3d
     c06: 49 83 fa 02                  	cmp	r10, 0x2
     c0a: 72 10                        	jb	0xc1c <.text+0x16c>
     c0c: 45 89 ca                     	mov	r10d, r9d
     c0f: 41 c1 ea 06                  	shr	r10d, 0x6
     c13: 41 83 e2 3f                  	and	r10d, 0x3f
     c17: 45 0f b6 34 3a               	movzx	r14d, byte ptr [r10 + rdi]
     c1c: 44 88 74 08 02               	mov	byte ptr [rax + rcx + 0x2], r14b
     c21: 45 84 db                     	test	r11b, r11b
     c24: 0f 84 46 ff ff ff            	je	0xb70 <.text+0xc0>
     c2a: 41 83 e1 3f                  	and	r9d, 0x3f
     c2e: 41 0f b6 1c 39               	movzx	ebx, byte ptr [r9 + rdi]
     c33: e9 38 ff ff ff               	jmp	0xb70 <.text+0xc0>
     c38: 31 c0                        	xor	eax, eax
     c3a: eb 06                        	jmp	0xc42 <.text+0x192>
     c3c: 31 c9                        	xor	ecx, ecx
     c3e: c6 04 08 00                  	mov	byte ptr [rax + rcx], 0x0
     c42: 5b                           	pop	rbx
     c43: 41 5e                        	pop	r14
     c45: 5d                           	pop	rbp
     c46: c3                           	ret
     c47: cc                           	int3
     c48: cc                           	int3
     c49: cc                           	int3
     c4a: cc                           	int3
     c4b: cc                           	int3
     c4c: cc                           	int3
     c4d: cc                           	int3
     c4e: cc                           	int3
     c4f: cc                           	int3
     c50: 55                           	push	rbp
     c51: 48 89 e5                     	mov	rbp, rsp
     c54: 41 57                        	push	r15
     c56: 41 56                        	push	r14
     c58: 41 54                        	push	r12
     c5a: 53                           	push	rbx
     c5b: 48 81 ec 20 01 00 00         	sub	rsp, 0x120
     c62: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
     c6b: 48 89 45 d8                  	mov	qword ptr [rbp - 0x28], rax
     c6f: 48 8d 3d 0b fc ff ff         	lea	rdi, [rip - 0x3f5]      # 0x881
     c76: 48 8d 35 5f fc ff ff         	lea	rsi, [rip - 0x3a1]      # 0x8dc
     c7d: e8 8e 09 00 00               	call	0x1610 <fopen@plt>
     c82: 48 85 c0                     	test	rax, rax
     c85: 74 68                        	je	0xcef <.text+0x23f>
     c87: 48 89 c3                     	mov	rbx, rax
     c8a: c7 85 cc fe ff ff 00 00 00 00	mov	dword ptr [rbp - 0x134], 0x0
     c94: 4c 8d b5 d0 fe ff ff         	lea	r14, [rbp - 0x130]
     c9b: 4c 8d 3d 2c fc ff ff         	lea	r15, [rip - 0x3d4]      # 0x8ce
     ca2: 4c 8d a5 cc fe ff ff         	lea	r12, [rbp - 0x134]
     ca9: 0f 1f 80 00 00 00 00         	nop	dword ptr [rax]
     cb0: 4c 89 f7                     	mov	rdi, r14
     cb3: be 00 01 00 00               	mov	esi, 0x100
     cb8: 48 89 da                     	mov	rdx, rbx
     cbb: e8 60 09 00 00               	call	0x1620 <fgets@plt>
     cc0: 48 85 c0                     	test	rax, rax
     cc3: 74 15                        	je	0xcda <.text+0x22a>
     cc5: 4c 89 f7                     	mov	rdi, r14
     cc8: 4c 89 fe                     	mov	rsi, r15
     ccb: 4c 89 e2                     	mov	rdx, r12
     cce: 31 c0                        	xor	eax, eax
     cd0: e8 5b 09 00 00               	call	0x1630 <sscanf@plt>
     cd5: 83 f8 01                     	cmp	eax, 0x1
     cd8: 75 d6                        	jne	0xcb0 <.text+0x200>
     cda: 48 89 df                     	mov	rdi, rbx
     cdd: e8 5e 09 00 00               	call	0x1640 <fclose@plt>
     ce2: 83 bd cc fe ff ff 00         	cmp	dword ptr [rbp - 0x134], 0x0
     ce9: 0f 8f 9b 00 00 00            	jg	0xd8a <.text+0x2da>
     cef: 48 8d 3d b3 fb ff ff         	lea	rdi, [rip - 0x44d]      # 0x8a9
     cf6: 48 8d 35 df fb ff ff         	lea	rsi, [rip - 0x421]      # 0x8dc
     cfd: e8 0e 09 00 00               	call	0x1610 <fopen@plt>
     d02: 48 85 c0                     	test	rax, rax
     d05: 74 64                        	je	0xd6b <.text+0x2bb>
     d07: 48 89 c3                     	mov	rbx, rax
     d0a: c7 85 cc fe ff ff 00 00 00 00	mov	dword ptr [rbp - 0x134], 0x0
     d14: 4c 8d b5 d0 fe ff ff         	lea	r14, [rbp - 0x130]
     d1b: 4c 8d 3d ac fb ff ff         	lea	r15, [rip - 0x454]      # 0x8ce
     d22: 4c 8d a5 cc fe ff ff         	lea	r12, [rbp - 0x134]
     d29: 0f 1f 80 00 00 00 00         	nop	dword ptr [rax]
     d30: 4c 89 f7                     	mov	rdi, r14
     d33: be 00 01 00 00               	mov	esi, 0x100
     d38: 48 89 da                     	mov	rdx, rbx
     d3b: e8 e0 08 00 00               	call	0x1620 <fgets@plt>
     d40: 48 85 c0                     	test	rax, rax
     d43: 74 15                        	je	0xd5a <.text+0x2aa>
     d45: 4c 89 f7                     	mov	rdi, r14
     d48: 4c 89 fe                     	mov	rsi, r15
     d4b: 4c 89 e2                     	mov	rdx, r12
     d4e: 31 c0                        	xor	eax, eax
     d50: e8 db 08 00 00               	call	0x1630 <sscanf@plt>
     d55: 83 f8 01                     	cmp	eax, 0x1
     d58: 75 d6                        	jne	0xd30 <.text+0x280>
     d5a: 48 89 df                     	mov	rdi, rbx
     d5d: e8 de 08 00 00               	call	0x1640 <fclose@plt>
     d62: 83 bd cc fe ff ff 00         	cmp	dword ptr [rbp - 0x134], 0x0
     d69: 7f 1f                        	jg	0xd8a <.text+0x2da>
     d6b: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
     d74: 48 3b 45 d8                  	cmp	rax, qword ptr [rbp - 0x28]
     d78: 75 1a                        	jne	0xd94 <.text+0x2e4>
     d7a: 48 81 c4 20 01 00 00         	add	rsp, 0x120
     d81: 5b                           	pop	rbx
     d82: 41 5c                        	pop	r12
     d84: 41 5e                        	pop	r14
     d86: 41 5f                        	pop	r15
     d88: 5d                           	pop	rbp
     d89: c3                           	ret
     d8a: bf ff ff ff ff               	mov	edi, 0xffffffff
     d8f: e8 bc 08 00 00               	call	0x1650 <_exit@plt>
     d94: e8 c7 08 00 00               	call	0x1660 <__stack_chk_fail@plt>
     d99: cc                           	int3
     d9a: cc                           	int3
     d9b: cc                           	int3
     d9c: cc                           	int3
     d9d: cc                           	int3
     d9e: cc                           	int3
     d9f: cc                           	int3

0000000000000da0 <JNI_OnLoad>:
     da0: 55                           	push	rbp
     da1: 48 89 e5                     	mov	rbp, rsp
     da4: 41 57                        	push	r15
     da6: 41 56                        	push	r14
     da8: 53                           	push	rbx
     da9: 48 83 ec 18                  	sub	rsp, 0x18
     dad: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
     db6: 48 89 45 e0                  	mov	qword ptr [rbp - 0x20], rax
     dba: 48 c7 45 d8 00 00 00 00      	mov	qword ptr [rbp - 0x28], 0x0
     dc2: 48 8b 07                     	mov	rax, qword ptr [rdi]
     dc5: 48 8d 75 d8                  	lea	rsi, [rbp - 0x28]
     dc9: ba 06 00 01 00               	mov	edx, 0x10006
     dce: ff 50 30                     	call	qword ptr [rax + 0x30]
     dd1: bb ff ff ff ff               	mov	ebx, 0xffffffff
     dd6: 85 c0                        	test	eax, eax
     dd8: 75 55                        	jne	0xe2f <JNI_OnLoad+0x8f>
     dda: 48 8b 7d d8                  	mov	rdi, qword ptr [rbp - 0x28]
     dde: 48 8b 07                     	mov	rax, qword ptr [rdi]
     de1: 48 8d 35 17 fb ff ff         	lea	rsi, [rip - 0x4e9]      # 0x8ff
     de8: ff 50 30                     	call	qword ptr [rax + 0x30]
     deb: 48 85 c0                     	test	rax, rax
     dee: 74 3f                        	je	0xe2f <JNI_OnLoad+0x8f>
     df0: 49 89 c6                     	mov	r14, rax
     df3: 48 8b 7d d8                  	mov	rdi, qword ptr [rbp - 0x28]
     df7: 48 8b 07                     	mov	rax, qword ptr [rdi]
     dfa: 48 8d 15 bf 48 00 00         	lea	rdx, [rip + 0x48bf]     # 0x56c0
     e01: 4c 89 f6                     	mov	rsi, r14
     e04: b9 01 00 00 00               	mov	ecx, 0x1
     e09: ff 90 b8 06 00 00            	call	qword ptr [rax + 0x6b8]
     e0f: 41 89 c7                     	mov	r15d, eax
     e12: 48 8b 7d d8                  	mov	rdi, qword ptr [rbp - 0x28]
     e16: 48 8b 07                     	mov	rax, qword ptr [rdi]
     e19: 4c 89 f6                     	mov	rsi, r14
     e1c: ff 90 b8 00 00 00            	call	qword ptr [rax + 0xb8]
     e22: 31 db                        	xor	ebx, ebx
     e24: 41 f7 df                     	neg	r15d
     e27: 19 db                        	sbb	ebx, ebx
     e29: 81 cb 06 00 01 00            	or	ebx, 0x10006
     e2f: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
     e38: 48 3b 45 e0                  	cmp	rax, qword ptr [rbp - 0x20]
     e3c: 75 0d                        	jne	0xe4b <JNI_OnLoad+0xab>
     e3e: 89 d8                        	mov	eax, ebx
     e40: 48 83 c4 18                  	add	rsp, 0x18
     e44: 5b                           	pop	rbx
     e45: 41 5e                        	pop	r14
     e47: 41 5f                        	pop	r15
     e49: 5d                           	pop	rbp
     e4a: c3                           	ret
     e4b: e8 10 08 00 00               	call	0x1660 <__stack_chk_fail@plt>
     e50: 55                           	push	rbp
     e51: 48 89 e5                     	mov	rbp, rsp
     e54: 41 57                        	push	r15
     e56: 41 56                        	push	r14
     e58: 41 55                        	push	r13
     e5a: 41 54                        	push	r12
     e5c: 53                           	push	rbx
     e5d: 48 81 ec b8 00 00 00         	sub	rsp, 0xb8
     e64: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
     e6d: 48 89 45 d0                  	mov	qword ptr [rbp - 0x30], rax
     e71: 48 85 d2                     	test	rdx, rdx
     e74: 0f 84 54 06 00 00            	je	0x14ce <JNI_OnLoad+0x72e>
     e7a: 49 89 d5                     	mov	r13, rdx
     e7d: 48 8b 07                     	mov	rax, qword ptr [rdi]
     e80: 45 31 e4                     	xor	r12d, r12d
     e83: 48 89 bd 40 ff ff ff         	mov	qword ptr [rbp - 0xc0], rdi
     e8a: 48 89 d6                     	mov	rsi, rdx
     e8d: 31 d2                        	xor	edx, edx
     e8f: ff 90 48 05 00 00            	call	qword ptr [rax + 0x548]
     e95: 48 85 c0                     	test	rax, rax
     e98: 0f 84 01 07 00 00            	je	0x159f <JNI_OnLoad+0x7ff>
     e9e: 49 89 c6                     	mov	r14, rax
     ea1: 48 89 c7                     	mov	rdi, rax
     ea4: e8 47 07 00 00               	call	0x15f0 <strlen@plt>
     ea9: 48 83 f8 1d                  	cmp	rax, 0x1d
     ead: 0f 82 23 06 00 00            	jb	0x14d6 <JNI_OnLoad+0x736>
     eb3: bf 18 00 00 00               	mov	edi, 0x18
     eb8: e8 43 07 00 00               	call	0x1600 <malloc@plt>
     ebd: 48 85 c0                     	test	rax, rax
     ec0: 0f 84 10 06 00 00            	je	0x14d6 <JNI_OnLoad+0x736>
     ec6: 49 89 c7                     	mov	r15, rax
     ec9: 49 8b 46 15                  	mov	rax, qword ptr [r14 + 0x15]
     ecd: 49 89 47 0f                  	mov	qword ptr [r15 + 0xf], rax
     ed1: f3 41 0f 6f 46 06            	movdqu	xmm0, xmmword ptr [r14 + 0x6]
     ed7: f3 41 0f 7f 07               	movdqu	xmmword ptr [r15], xmm0
     edc: 41 c6 47 17 00               	mov	byte ptr [r15 + 0x17], 0x0
     ee1: be 18 00 00 00               	mov	esi, 0x18
     ee6: 4c 89 ff                     	mov	rdi, r15
     ee9: e8 82 07 00 00               	call	0x1670 <__strlen_chk@plt>
     eee: 4c 89 ff                     	mov	rdi, r15
     ef1: 48 89 c6                     	mov	rsi, rax
     ef4: e8 e7 fb ff ff               	call	0xae0 <.text+0x30>
     ef9: 45 31 e4                     	xor	r12d, r12d
     efc: 48 85 c0                     	test	rax, rax
     eff: 0f 84 de 05 00 00            	je	0x14e3 <JNI_OnLoad+0x743>
     f05: 48 8d 35 d2 f9 ff ff         	lea	rsi, [rip - 0x62e]      # 0x8de
     f0c: 48 89 85 70 ff ff ff         	mov	qword ptr [rbp - 0x90], rax
     f13: 48 89 c7                     	mov	rdi, rax
     f16: e8 65 07 00 00               	call	0x1680 <strcmp@plt>
     f1b: 85 c0                        	test	eax, eax
     f1d: 0f 85 52 06 00 00            	jne	0x1575 <JNI_OnLoad+0x7d5>
     f23: 4c 89 f7                     	mov	rdi, r14
     f26: e8 c5 06 00 00               	call	0x15f0 <strlen@plt>
     f2b: 48 83 f8 35                  	cmp	rax, 0x35
     f2f: 0f 82 b5 05 00 00            	jb	0x14ea <JNI_OnLoad+0x74a>
     f35: bf 19 00 00 00               	mov	edi, 0x19
     f3a: e8 c1 06 00 00               	call	0x1600 <malloc@plt>
     f3f: 45 31 e4                     	xor	r12d, r12d
     f42: 48 85 c0                     	test	rax, rax
     f45: 0f 84 a2 05 00 00            	je	0x14ed <JNI_OnLoad+0x74d>
     f4b: 49 8b 4e 2d                  	mov	rcx, qword ptr [r14 + 0x2d]
     f4f: 48 89 48 10                  	mov	qword ptr [rax + 0x10], rcx
     f53: f3 41 0f 6f 46 1d            	movdqu	xmm0, xmmword ptr [r14 + 0x1d]
     f59: f3 0f 7f 00                  	movdqu	xmmword ptr [rax], xmm0
     f5d: c6 40 18 00                  	mov	byte ptr [rax + 0x18], 0x0
     f61: be 19 00 00 00               	mov	esi, 0x19
     f66: 48 89 85 78 ff ff ff         	mov	qword ptr [rbp - 0x88], rax
     f6d: 48 89 c7                     	mov	rdi, rax
     f70: e8 fb 06 00 00               	call	0x1670 <__strlen_chk@plt>
     f75: 48 83 f8 ef                  	cmp	rax, -0x11
     f79: 0f 87 ea 05 00 00            	ja	0x1569 <JNI_OnLoad+0x7c9>
     f7f: 89 c1                        	mov	ecx, eax
     f81: 83 e1 0f                     	and	ecx, 0xf
     f84: bb 10 00 00 00               	mov	ebx, 0x10
     f89: 48 29 cb                     	sub	rbx, rcx
     f8c: 48 8d 3c 03                  	lea	rdi, [rbx + rax]
     f90: 48 89 bd 50 ff ff ff         	mov	qword ptr [rbp - 0xb0], rdi
     f97: 48 89 85 58 ff ff ff         	mov	qword ptr [rbp - 0xa8], rax
     f9e: e8 5d 06 00 00               	call	0x1600 <malloc@plt>
     fa3: 48 85 c0                     	test	rax, rax
     fa6: 0f 84 bd 05 00 00            	je	0x1569 <JNI_OnLoad+0x7c9>
     fac: 4c 89 bd 68 ff ff ff         	mov	qword ptr [rbp - 0x98], r15
     fb3: 41 0f 10 07                  	movups	xmm0, xmmword ptr [r15]
     fb7: 0f 29 45 b0                  	movaps	xmmword ptr [rbp - 0x50], xmm0
     fbb: 66 0f 6e c3                  	movd	xmm0, ebx
     fbf: 66 0f 60 c0                  	punpcklbw	xmm0, xmm0      # xmm0 = xmm0[0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7]
     fc3: f2 0f 70 f0 00               	pshuflw	xmm6, xmm0, 0x0         # xmm6 = xmm0[0,0,0,0,4,5,6,7]
     fc8: 31 ff                        	xor	edi, edi
     fca: 0f b6 cb                     	movzx	ecx, bl
     fcd: 66 0f 6e f9                  	movd	xmm7, ecx
     fd1: 66 0f ef c0                  	pxor	xmm0, xmm0
     fd5: 66 0f 38 00 f8               	pshufb	xmm7, xmm0
     fda: 66 44 0f 6e 05 9d f7 ff ff   	movd	xmm8, dword ptr [rip - 0x863] # 0x780
     fe3: 66 44 0f 6e 0d c4 f7 ff ff   	movd	xmm9, dword ptr [rip - 0x83c] # 0x7b0
     fec: 66 44 0f 6e 15 0b f8 ff ff   	movd	xmm10, dword ptr [rip - 0x7f5] # 0x800
     ff5: 66 44 0f 6e 1d a2 f7 ff ff   	movd	xmm11, dword ptr [rip - 0x85e] # 0x7a0
     ffe: 66 44 0f 6f 25 89 f7 ff ff   	movdqa	xmm12, xmmword ptr [rip - 0x877] # 0x790
    1007: 66 44 0f 6f 2d 10 f8 ff ff   	movdqa	xmm13, xmmword ptr [rip - 0x7f0] # 0x820
    1010: 66 44 0f 6f 35 57 f7 ff ff   	movdqa	xmm14, xmmword ptr [rip - 0x8a9] # 0x770
    1019: 66 44 0f 6f 3d 3e f7 ff ff   	movdqa	xmm15, xmmword ptr [rip - 0x8c2] # 0x760
    1022: 48 8b 9d 70 ff ff ff         	mov	rbx, qword ptr [rbp - 0x90]
    1029: 48 89 85 60 ff ff ff         	mov	qword ptr [rbp - 0xa0], rax
    1030: 66 0f 7f b5 20 ff ff ff      	movdqa	xmmword ptr [rbp - 0xe0], xmm6
    1038: 66 0f 7f bd 30 ff ff ff      	movdqa	xmmword ptr [rbp - 0xd0], xmm7
    1040: 66 0f 7f 7d c0               	movdqa	xmmword ptr [rbp - 0x40], xmm7
    1045: 48 8b 95 58 ff ff ff         	mov	rdx, qword ptr [rbp - 0xa8]
    104c: 66 0f 6f e6                  	movdqa	xmm4, xmm6
    1050: 66 0f 6f ee                  	movdqa	xmm5, xmm6
    1054: 66 0f 6f de                  	movdqa	xmm3, xmm6
    1058: 66 0f 6f d6                  	movdqa	xmm2, xmm6
    105c: 48 89 bd 48 ff ff ff         	mov	qword ptr [rbp - 0xb8], rdi
    1063: 48 29 fa                     	sub	rdx, rdi
    1066: 0f 86 ae 00 00 00            	jbe	0x111a <JNI_OnLoad+0x37a>
    106c: 48 83 fa 10                  	cmp	rdx, 0x10
    1070: b8 10 00 00 00               	mov	eax, 0x10
    1075: 48 0f 43 d0                  	cmovae	rdx, rax
    1079: 48 8b 85 78 ff ff ff         	mov	rax, qword ptr [rbp - 0x88]
    1080: 48 8b 8d 48 ff ff ff         	mov	rcx, qword ptr [rbp - 0xb8]
    1087: 48 8d 34 08                  	lea	rsi, [rax + rcx]
    108b: b9 10 00 00 00               	mov	ecx, 0x10
    1090: 48 8d 7d c0                  	lea	rdi, [rbp - 0x40]
    1094: e8 f7 05 00 00               	call	0x1690 <__memcpy_chk@plt>
    1099: 66 44 0f 6f 3d be f6 ff ff   	movdqa	xmm15, xmmword ptr [rip - 0x942] # 0x760
    10a2: 66 44 0f 6f 35 c5 f6 ff ff   	movdqa	xmm14, xmmword ptr [rip - 0x93b] # 0x770
    10ab: 66 44 0f 6f 2d 6c f7 ff ff   	movdqa	xmm13, xmmword ptr [rip - 0x894] # 0x820
    10b4: 66 44 0f 6f 25 d3 f6 ff ff   	movdqa	xmm12, xmmword ptr [rip - 0x92d] # 0x790
    10bd: 66 44 0f 6e 1d da f6 ff ff   	movd	xmm11, dword ptr [rip - 0x926] # 0x7a0
    10c6: 66 44 0f 6e 15 31 f7 ff ff   	movd	xmm10, dword ptr [rip - 0x8cf] # 0x800
    10cf: 66 44 0f 6e 0d d8 f6 ff ff   	movd	xmm9, dword ptr [rip - 0x928] # 0x7b0
    10d8: 66 44 0f 6e 05 9f f6 ff ff   	movd	xmm8, dword ptr [rip - 0x961] # 0x780
    10e1: 66 0f 6f bd 30 ff ff ff      	movdqa	xmm7, xmmword ptr [rbp - 0xd0]
    10e9: 66 0f 6f b5 20 ff ff ff      	movdqa	xmm6, xmmword ptr [rbp - 0xe0]
    10f1: 66 0f 6f 55 c0               	movdqa	xmm2, xmmword ptr [rbp - 0x40]
    10f6: 66 0f 6f e2                  	movdqa	xmm4, xmm2
    10fa: 66 41 0f 38 00 e0            	pshufb	xmm4, xmm8
    1100: 66 0f 6f ea                  	movdqa	xmm5, xmm2
    1104: 66 41 0f 38 00 e9            	pshufb	xmm5, xmm9
    110a: 66 0f 6f da                  	movdqa	xmm3, xmm2
    110e: 66 41 0f 38 00 da            	pshufb	xmm3, xmm10
    1114: 66 41 0f 38 00 d3            	pshufb	xmm2, xmm11
    111a: f3 0f 6f 0b                  	movdqu	xmm1, xmmword ptr [rbx]
    111e: 66 0f 6f c1                  	movdqa	xmm0, xmm1
    1122: 66 41 0f 38 00 c3            	pshufb	xmm0, xmm11
    1128: 66 0f ef c2                  	pxor	xmm0, xmm2
    112c: 66 0f 6f d1                  	movdqa	xmm2, xmm1
    1130: 66 41 0f 38 00 d2            	pshufb	xmm2, xmm10
    1136: 66 0f ef d3                  	pxor	xmm2, xmm3
    113a: 66 0f 6f d9                  	movdqa	xmm3, xmm1
    113e: 66 41 0f 38 00 d9            	pshufb	xmm3, xmm9
    1144: 66 0f ef dd                  	pxor	xmm3, xmm5
    1148: 66 41 0f 38 00 c8            	pshufb	xmm1, xmm8
    114e: 66 0f ef cc                  	pxor	xmm1, xmm4
    1152: 66 0f 6f e0                  	movdqa	xmm4, xmm0
    1156: 66 0f 60 e2                  	punpcklbw	xmm4, xmm2      # xmm4 = xmm4[0],xmm2[0],xmm4[1],xmm2[1],xmm4[2],xmm2[2],xmm4[3],xmm2[3],xmm4[4],xmm2[4],xmm4[5],xmm2[5],xmm4[6],xmm2[6],xmm4[7],xmm2[7]
    115a: 66 0f 61 e3                  	punpcklwd	xmm4, xmm3      # xmm4 = xmm4[0],xmm3[0],xmm4[1],xmm3[1],xmm4[2],xmm3[2],xmm4[3],xmm3[3]
    115e: 66 41 0f 38 00 e4            	pshufb	xmm4, xmm12
    1164: 66 0f 6f e9                  	movdqa	xmm5, xmm1
    1168: 66 41 0f 38 00 ed            	pshufb	xmm5, xmm13
    116e: 66 0f eb ec                  	por	xmm5, xmm4
    1172: 66 41 0f 38 00 ee            	pshufb	xmm5, xmm14
    1178: 66 0f 6f e3                  	movdqa	xmm4, xmm3
    117c: 66 41 0f 38 00 e7            	pshufb	xmm4, xmm15
    1182: 66 0f eb e5                  	por	xmm4, xmm5
    1186: 66 0f 70 e9 44               	pshufd	xmm5, xmm1, 0x44        # xmm5 = xmm1[0,1,0,1]
    118b: 66 0f 3a 0e ec df            	pblendw	xmm5, xmm4, 0xdf        # xmm5 = xmm4[0,1,2,3,4],xmm5[5],xmm4[6,7]
    1191: 66 0f 38 00 2d 26 f6 ff ff   	pshufb	xmm5, xmmword ptr [rip - 0x9da] # 0x7c0
    119a: 66 0f 6f e3                  	movdqa	xmm4, xmm3
    119e: 66 0f 38 00 25 29 f6 ff ff   	pshufb	xmm4, xmmword ptr [rip - 0x9d7] # 0x7d0
    11a7: 66 0f eb e5                  	por	xmm4, xmm5
    11ab: 66 0f 38 00 25 5c f6 ff ff   	pshufb	xmm4, xmmword ptr [rip - 0x9a4] # 0x810
    11b4: 66 0f 6f e9                  	movdqa	xmm5, xmm1
    11b8: 66 0f 38 00 2d 6f f6 ff ff   	pshufb	xmm5, xmmword ptr [rip - 0x991] # 0x830
    11c1: 66 0f eb ec                  	por	xmm5, xmm4
    11c5: 66 0f 7f 6d c0               	movdqa	xmmword ptr [rbp - 0x40], xmm5
    11ca: 66 0f 38 00 1d 0d f6 ff ff   	pshufb	xmm3, xmmword ptr [rip - 0x9f3] # 0x7e0
    11d3: 66 0f 38 00 0d 14 f6 ff ff   	pshufb	xmm1, xmmword ptr [rip - 0x9ec] # 0x7f0
    11dc: 66 0f eb cb                  	por	xmm1, xmm3
    11e0: 66 0f 38 31 c0               	pmovzxbd	xmm0, xmm0              # xmm0 = xmm0[0],zero,zero,zero,xmm0[1],zero,zero,zero,xmm0[2],zero,zero,zero,xmm0[3],zero,zero,zero
    11e5: 66 0f 38 31 d2               	pmovzxbd	xmm2, xmm2              # xmm2 = xmm2[0],zero,zero,zero,xmm2[1],zero,zero,zero,xmm2[2],zero,zero,zero,xmm2[3],zero,zero,zero
    11ea: 66 0f 72 f2 08               	pslld	xmm2, 0x8
    11ef: 66 0f eb c2                  	por	xmm0, xmm2
    11f3: 66 0f eb c1                  	por	xmm0, xmm1
    11f7: bf ed ff ff ff               	mov	edi, 0xffffffed
    11fc: 41 b9 b9 79 37 9e            	mov	r9d, 0x9e3779b9
    1202: 66 66 66 66 66 2e 0f 1f 84 00 00 00 00 00    	nop	word ptr cs:[rax + rax]
    1210: 44 89 ce                     	mov	esi, r9d
    1213: c1 ee 02                     	shr	esi, 0x2
    1216: 66 41 0f 3a 16 c0 03         	pextrd	r8d, xmm0, 0x3
    121d: 83 e6 03                     	and	esi, 0x3
    1220: 44 89 c0                     	mov	eax, r8d
    1223: 66 0f 3a 16 c1 01            	pextrd	ecx, xmm0, 0x1
    1229: c1 e8 05                     	shr	eax, 0x5
    122c: 8d 14 8d 00 00 00 00         	lea	edx, [4*rcx]
    1233: 31 c2                        	xor	edx, eax
    1235: 89 c8                        	mov	eax, ecx
    1237: c1 e8 03                     	shr	eax, 0x3
    123a: 45 89 c3                     	mov	r11d, r8d
    123d: 41 c1 e3 04                  	shl	r11d, 0x4
    1241: 41 31 c3                     	xor	r11d, eax
    1244: 41 01 d3                     	add	r11d, edx
    1247: 44 89 ca                     	mov	edx, r9d
    124a: 31 ca                        	xor	edx, ecx
    124c: 8b 44 b5 b0                  	mov	eax, dword ptr [rbp + 4*rsi - 0x50]
    1250: 44 31 c0                     	xor	eax, r8d
    1253: 01 d0                        	add	eax, edx
    1255: 66 41 0f 3a 16 c2 02         	pextrd	r10d, xmm0, 0x2
    125c: 44 31 d8                     	xor	eax, r11d
    125f: 42 8d 14 95 00 00 00 00      	lea	edx, [4*r10]
    1267: 45 89 d3                     	mov	r11d, r10d
    126a: 41 c1 eb 03                  	shr	r11d, 0x3
    126e: 66 41 0f 7e c7               	movd	r15d, xmm0
    1273: 41 01 c7                     	add	r15d, eax
    1276: 44 89 f8                     	mov	eax, r15d
    1279: c1 e8 05                     	shr	eax, 0x5
    127c: 31 d0                        	xor	eax, edx
    127e: 44 89 fa                     	mov	edx, r15d
    1281: c1 e2 04                     	shl	edx, 0x4
    1284: 44 31 da                     	xor	edx, r11d
    1287: 41 89 f3                     	mov	r11d, esi
    128a: 41 83 f3 01                  	xor	r11d, 0x1
    128e: 01 c2                        	add	edx, eax
    1290: 45 89 cc                     	mov	r12d, r9d
    1293: 45 31 d4                     	xor	r12d, r10d
    1296: 42 8b 5c 9d b0               	mov	ebx, dword ptr [rbp + 4*r11 - 0x50]
    129b: 44 31 fb                     	xor	ebx, r15d
    129e: 44 01 e3                     	add	ebx, r12d
    12a1: 46 8d 1c 85 00 00 00 00      	lea	r11d, [4*r8]
    12a9: 31 d3                        	xor	ebx, edx
    12ab: 44 89 c2                     	mov	edx, r8d
    12ae: c1 ea 03                     	shr	edx, 0x3
    12b1: 01 cb                        	add	ebx, ecx
    12b3: 89 d9                        	mov	ecx, ebx
    12b5: c1 e9 05                     	shr	ecx, 0x5
    12b8: 44 31 d9                     	xor	ecx, r11d
    12bb: 41 89 db                     	mov	r11d, ebx
    12be: 41 c1 e3 04                  	shl	r11d, 0x4
    12c2: 41 31 d3                     	xor	r11d, edx
    12c5: 89 f2                        	mov	edx, esi
    12c7: 83 f2 02                     	xor	edx, 0x2
    12ca: 41 01 cb                     	add	r11d, ecx
    12cd: 44 89 c1                     	mov	ecx, r8d
    12d0: 44 31 c9                     	xor	ecx, r9d
    12d3: 8b 54 95 b0                  	mov	edx, dword ptr [rbp + 4*rdx - 0x50]
    12d7: 31 da                        	xor	edx, ebx
    12d9: 01 ca                        	add	edx, ecx
    12db: 44 31 da                     	xor	edx, r11d
    12de: 44 01 d2                     	add	edx, r10d
    12e1: 89 d1                        	mov	ecx, edx
    12e3: c1 e9 05                     	shr	ecx, 0x5
    12e6: 46 8d 14 bd 00 00 00 00      	lea	r10d, [4*r15]
    12ee: 41 31 ca                     	xor	r10d, ecx
    12f1: 44 89 f9                     	mov	ecx, r15d
    12f4: c1 e9 03                     	shr	ecx, 0x3
    12f7: 41 89 d3                     	mov	r11d, edx
    12fa: 41 c1 e3 04                  	shl	r11d, 0x4
    12fe: 41 31 cb                     	xor	r11d, ecx
    1301: 83 f6 03                     	xor	esi, 0x3
    1304: 44 89 f8                     	mov	eax, r15d
    1307: 44 31 c8                     	xor	eax, r9d
    130a: 8b 4c b5 b0                  	mov	ecx, dword ptr [rbp + 4*rsi - 0x50]
    130e: 31 d1                        	xor	ecx, edx
    1310: 01 c1                        	add	ecx, eax
    1312: 45 01 d3                     	add	r11d, r10d
    1315: 44 31 d9                     	xor	ecx, r11d
    1318: 44 01 c1                     	add	ecx, r8d
    131b: 66 41 0f 6e c7               	movd	xmm0, r15d
    1320: 66 0f 3a 22 c3 01            	pinsrd	xmm0, ebx, 0x1
    1326: 66 0f 3a 22 c2 02            	pinsrd	xmm0, edx, 0x2
    132c: 66 0f 3a 22 c1 03            	pinsrd	xmm0, ecx, 0x3
    1332: 41 81 c1 b9 79 37 9e         	add	r9d, 0x9e3779b9
    1339: ff c7                        	inc	edi
    133b: 0f 85 cf fe ff ff            	jne	0x1210 <JNI_OnLoad+0x470>
    1341: 4c 89 f8                     	mov	rax, r15
    1344: 48 8b b5 60 ff ff ff         	mov	rsi, qword ptr [rbp - 0xa0]
    134b: 48 8b bd 48 ff ff ff         	mov	rdi, qword ptr [rbp - 0xb8]
    1352: 88 04 3e                     	mov	byte ptr [rsi + rdi], al
    1355: 88 64 3e 01                  	mov	byte ptr [rsi + rdi + 0x1], ah
    1359: 49 89 f0                     	mov	r8, rsi
    135c: 89 c6                        	mov	esi, eax
    135e: c1 ee 10                     	shr	esi, 0x10
    1361: 41 88 74 38 02               	mov	byte ptr [r8 + rdi + 0x2], sil
    1366: c1 e8 18                     	shr	eax, 0x18
    1369: 41 88 44 38 03               	mov	byte ptr [r8 + rdi + 0x3], al
    136e: 4c 89 c0                     	mov	rax, r8
    1371: 41 88 5c 38 04               	mov	byte ptr [r8 + rdi + 0x4], bl
    1376: 88 7c 38 05                  	mov	byte ptr [rax + rdi + 0x5], bh
    137a: 89 de                        	mov	esi, ebx
    137c: c1 ee 10                     	shr	esi, 0x10
    137f: 41 88 74 38 06               	mov	byte ptr [r8 + rdi + 0x6], sil
    1384: c1 eb 18                     	shr	ebx, 0x18
    1387: 41 88 5c 38 07               	mov	byte ptr [r8 + rdi + 0x7], bl
    138c: 41 88 54 38 08               	mov	byte ptr [r8 + rdi + 0x8], dl
    1391: 88 74 38 09                  	mov	byte ptr [rax + rdi + 0x9], dh
    1395: 89 d6                        	mov	esi, edx
    1397: c1 ee 10                     	shr	esi, 0x10
    139a: 41 88 74 38 0a               	mov	byte ptr [r8 + rdi + 0xa], sil
    139f: c1 ea 18                     	shr	edx, 0x18
    13a2: 41 88 54 38 0b               	mov	byte ptr [r8 + rdi + 0xb], dl
    13a7: 41 88 4c 38 0c               	mov	byte ptr [r8 + rdi + 0xc], cl
    13ac: 88 6c 38 0d                  	mov	byte ptr [rax + rdi + 0xd], ch
    13b0: 89 ca                        	mov	edx, ecx
    13b2: c1 ea 10                     	shr	edx, 0x10
    13b5: 41 88 54 38 0e               	mov	byte ptr [r8 + rdi + 0xe], dl
    13ba: c1 e9 18                     	shr	ecx, 0x18
    13bd: 41 88 4c 38 0f               	mov	byte ptr [r8 + rdi + 0xf], cl
    13c2: 49 8d 1c 38                  	lea	rbx, [r8 + rdi]
    13c6: 48 83 c7 10                  	add	rdi, 0x10
    13ca: 48 3b bd 50 ff ff ff         	cmp	rdi, qword ptr [rbp - 0xb0]
    13d1: 0f 82 69 fc ff ff            	jb	0x1040 <JNI_OnLoad+0x2a0>
    13d7: c6 45 c0 00                  	mov	byte ptr [rbp - 0x40], 0x0
    13db: c6 45 c1 00                  	mov	byte ptr [rbp - 0x3f], 0x0
    13df: c6 45 c2 00                  	mov	byte ptr [rbp - 0x3e], 0x0
    13e3: c6 45 c3 00                  	mov	byte ptr [rbp - 0x3d], 0x0
    13e7: c6 45 c4 00                  	mov	byte ptr [rbp - 0x3c], 0x0
    13eb: c6 45 c5 00                  	mov	byte ptr [rbp - 0x3b], 0x0
    13ef: c6 45 c6 00                  	mov	byte ptr [rbp - 0x3a], 0x0
    13f3: c6 45 c7 00                  	mov	byte ptr [rbp - 0x39], 0x0
    13f7: c6 45 c8 00                  	mov	byte ptr [rbp - 0x38], 0x0
    13fb: c6 45 c9 00                  	mov	byte ptr [rbp - 0x37], 0x0
    13ff: c6 45 ca 00                  	mov	byte ptr [rbp - 0x36], 0x0
    1403: c6 45 cb 00                  	mov	byte ptr [rbp - 0x35], 0x0
    1407: c6 45 cc 00                  	mov	byte ptr [rbp - 0x34], 0x0
    140b: c6 45 cd 00                  	mov	byte ptr [rbp - 0x33], 0x0
    140f: c6 45 ce 00                  	mov	byte ptr [rbp - 0x32], 0x0
    1413: c6 45 cf 00                  	mov	byte ptr [rbp - 0x31], 0x0
    1417: c6 45 a0 00                  	mov	byte ptr [rbp - 0x60], 0x0
    141b: c6 45 80 00                  	mov	byte ptr [rbp - 0x80], 0x0
    141f: c6 45 88 00                  	mov	byte ptr [rbp - 0x78], 0x0
    1423: c6 45 81 00                  	mov	byte ptr [rbp - 0x7f], 0x0
    1427: c6 45 90 00                  	mov	byte ptr [rbp - 0x70], 0x0
    142b: c6 45 82 00                  	mov	byte ptr [rbp - 0x7e], 0x0
    142f: c6 45 8a 00                  	mov	byte ptr [rbp - 0x76], 0x0
    1433: c6 45 83 00                  	mov	byte ptr [rbp - 0x7d], 0x0
    1437: c6 45 98 00                  	mov	byte ptr [rbp - 0x68], 0x0
    143b: c6 45 84 00                  	mov	byte ptr [rbp - 0x7c], 0x0
    143f: c6 45 8c 00                  	mov	byte ptr [rbp - 0x74], 0x0
    1443: c6 45 85 00                  	mov	byte ptr [rbp - 0x7b], 0x0
    1447: c6 45 94 00                  	mov	byte ptr [rbp - 0x6c], 0x0
    144b: c6 45 86 00                  	mov	byte ptr [rbp - 0x7a], 0x0
    144f: c6 45 8e 00                  	mov	byte ptr [rbp - 0x72], 0x0
    1453: c6 45 87 00                  	mov	byte ptr [rbp - 0x79], 0x0
    1457: c6 45 b0 00                  	mov	byte ptr [rbp - 0x50], 0x0
    145b: c6 45 b1 00                  	mov	byte ptr [rbp - 0x4f], 0x0
    145f: c6 45 b2 00                  	mov	byte ptr [rbp - 0x4e], 0x0
    1463: c6 45 b3 00                  	mov	byte ptr [rbp - 0x4d], 0x0
    1467: c6 45 b4 00                  	mov	byte ptr [rbp - 0x4c], 0x0
    146b: c6 45 b5 00                  	mov	byte ptr [rbp - 0x4b], 0x0
    146f: c6 45 b6 00                  	mov	byte ptr [rbp - 0x4a], 0x0
    1473: c6 45 b7 00                  	mov	byte ptr [rbp - 0x49], 0x0
    1477: c6 45 b8 00                  	mov	byte ptr [rbp - 0x48], 0x0
    147b: c6 45 b9 00                  	mov	byte ptr [rbp - 0x47], 0x0
    147f: c6 45 ba 00                  	mov	byte ptr [rbp - 0x46], 0x0
    1483: c6 45 bb 00                  	mov	byte ptr [rbp - 0x45], 0x0
    1487: c6 45 bc 00                  	mov	byte ptr [rbp - 0x44], 0x0
    148b: c6 45 bd 00                  	mov	byte ptr [rbp - 0x43], 0x0
    148f: c6 45 be 00                  	mov	byte ptr [rbp - 0x42], 0x0
    1493: c6 45 bf 00                  	mov	byte ptr [rbp - 0x41], 0x0
    1497: 48 89 c7                     	mov	rdi, rax
    149a: 48 8b 9d 50 ff ff ff         	mov	rbx, qword ptr [rbp - 0xb0]
    14a1: 48 89 de                     	mov	rsi, rbx
    14a4: e8 37 f6 ff ff               	call	0xae0 <.text+0x30>
    14a9: 48 89 c7                     	mov	rdi, rax
    14ac: 48 85 c0                     	test	rax, rax
    14af: 74 40                        	je	0x14f1 <JNI_OnLoad+0x751>
    14b1: 48 8d 35 78 f4 ff ff         	lea	rsi, [rip - 0xb88]      # 0x930
    14b8: 49 89 ff                     	mov	r15, rdi
    14bb: e8 c0 01 00 00               	call	0x1680 <strcmp@plt>
    14c0: 4c 89 ff                     	mov	rdi, r15
    14c3: 45 31 e4                     	xor	r12d, r12d
    14c6: 85 c0                        	test	eax, eax
    14c8: 41 0f 94 c4                  	sete	r12b
    14cc: eb 26                        	jmp	0x14f4 <JNI_OnLoad+0x754>
    14ce: 45 31 e4                     	xor	r12d, r12d
    14d1: e9 c9 00 00 00               	jmp	0x159f <JNI_OnLoad+0x7ff>
    14d6: 45 31 ff                     	xor	r15d, r15d
    14d9: 31 ff                        	xor	edi, edi
    14db: 45 31 e4                     	xor	r12d, r12d
    14de: e9 99 00 00 00               	jmp	0x157c <JNI_OnLoad+0x7dc>
    14e3: 31 ff                        	xor	edi, edi
    14e5: e9 92 00 00 00               	jmp	0x157c <JNI_OnLoad+0x7dc>
    14ea: 45 31 e4                     	xor	r12d, r12d
    14ed: 31 ff                        	xor	edi, edi
    14ef: eb 7f                        	jmp	0x1570 <JNI_OnLoad+0x7d0>
    14f1: 45 31 e4                     	xor	r12d, r12d
    14f4: 4c 8b bd 68 ff ff ff         	mov	r15, qword ptr [rbp - 0x98]
    14fb: e8 a0 01 00 00               	call	0x16a0 <free@plt>
    1500: 48 8b bd 60 ff ff ff         	mov	rdi, qword ptr [rbp - 0xa0]
    1507: 48 89 f8                     	mov	rax, rdi
    150a: f6 c3 07                     	test	bl, 0x7
    150d: 74 23                        	je	0x1532 <JNI_OnLoad+0x792>
    150f: 31 c9                        	xor	ecx, ecx
    1511: c6 04 0f 00                  	mov	byte ptr [rdi + rcx], 0x0
    1515: 48 ff c1                     	inc	rcx
    1518: 75 f7                        	jne	0x1511 <JNI_OnLoad+0x771>
    151a: 48 89 f8                     	mov	rax, rdi
    151d: 48 01 c8                     	add	rax, rcx
    1520: 48 8b 9d 58 ff ff ff         	mov	rbx, qword ptr [rbp - 0xa8]
    1527: 48 83 e3 f0                  	and	rbx, -0x10
    152b: 48 29 cb                     	sub	rbx, rcx
    152e: 48 83 c3 10                  	add	rbx, 0x10
    1532: 31 c9                        	xor	ecx, ecx
    1534: c6 04 08 00                  	mov	byte ptr [rax + rcx], 0x0
    1538: c6 44 08 01 00               	mov	byte ptr [rax + rcx + 0x1], 0x0
    153d: c6 44 08 02 00               	mov	byte ptr [rax + rcx + 0x2], 0x0
    1542: c6 44 08 03 00               	mov	byte ptr [rax + rcx + 0x3], 0x0
    1547: c6 44 08 04 00               	mov	byte ptr [rax + rcx + 0x4], 0x0
    154c: c6 44 08 05 00               	mov	byte ptr [rax + rcx + 0x5], 0x0
    1551: c6 44 08 06 00               	mov	byte ptr [rax + rcx + 0x6], 0x0
    1556: c6 44 08 07 00               	mov	byte ptr [rax + rcx + 0x7], 0x0
    155b: 48 83 c1 08                  	add	rcx, 0x8
    155f: 48 39 cb                     	cmp	rbx, rcx
    1562: 75 d0                        	jne	0x1534 <JNI_OnLoad+0x794>
    1564: e8 37 01 00 00               	call	0x16a0 <free@plt>
    1569: 48 8b bd 78 ff ff ff         	mov	rdi, qword ptr [rbp - 0x88]
    1570: e8 2b 01 00 00               	call	0x16a0 <free@plt>
    1575: 48 8b bd 70 ff ff ff         	mov	rdi, qword ptr [rbp - 0x90]
    157c: e8 1f 01 00 00               	call	0x16a0 <free@plt>
    1581: 4c 89 ff                     	mov	rdi, r15
    1584: e8 17 01 00 00               	call	0x16a0 <free@plt>
    1589: 48 8b bd 40 ff ff ff         	mov	rdi, qword ptr [rbp - 0xc0]
    1590: 48 8b 07                     	mov	rax, qword ptr [rdi]
    1593: 4c 89 ee                     	mov	rsi, r13
    1596: 4c 89 f2                     	mov	rdx, r14
    1599: ff 90 50 05 00 00            	call	qword ptr [rax + 0x550]
    159f: 64 48 8b 04 25 28 00 00 00   	mov	rax, qword ptr fs:[0x28]
    15a8: 48 3b 45 d0                  	cmp	rax, qword ptr [rbp - 0x30]
    15ac: 75 15                        	jne	0x15c3 <JNI_OnLoad+0x823>
    15ae: 44 89 e0                     	mov	eax, r12d
    15b1: 48 81 c4 b8 00 00 00         	add	rsp, 0xb8
    15b8: 5b                           	pop	rbx
    15b9: 41 5c                        	pop	r12
    15bb: 41 5d                        	pop	r13
    15bd: 41 5e                        	pop	r14
    15bf: 41 5f                        	pop	r15
    15c1: 5d                           	pop	rbp
    15c2: c3                           	ret
    15c3: e8 98 00 00 00               	call	0x1660 <__stack_chk_fail@plt>

Disassembly of section .plt:

00000000000015d0 <.plt>:
    15d0: ff 35 f2 42 00 00            	push	qword ptr [rip + 0x42f2] # 0x58c8
    15d6: ff 25 f4 42 00 00            	jmp	qword ptr [rip + 0x42f4] # 0x58d0
    15dc: 0f 1f 40 00                  	nop	dword ptr [rax]

00000000000015e0 <__cxa_finalize@plt>:
    15e0: ff 25 f2 42 00 00            	jmp	qword ptr [rip + 0x42f2] # 0x58d8
    15e6: 68 00 00 00 00               	push	0x0
    15eb: e9 e0 ff ff ff               	jmp	0x15d0 <.plt>

00000000000015f0 <strlen@plt>:
    15f0: ff 25 ea 42 00 00            	jmp	qword ptr [rip + 0x42ea] # 0x58e0
    15f6: 68 01 00 00 00               	push	0x1
    15fb: e9 d0 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001600 <malloc@plt>:
    1600: ff 25 e2 42 00 00            	jmp	qword ptr [rip + 0x42e2] # 0x58e8
    1606: 68 02 00 00 00               	push	0x2
    160b: e9 c0 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001610 <fopen@plt>:
    1610: ff 25 da 42 00 00            	jmp	qword ptr [rip + 0x42da] # 0x58f0
    1616: 68 03 00 00 00               	push	0x3
    161b: e9 b0 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001620 <fgets@plt>:
    1620: ff 25 d2 42 00 00            	jmp	qword ptr [rip + 0x42d2] # 0x58f8
    1626: 68 04 00 00 00               	push	0x4
    162b: e9 a0 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001630 <sscanf@plt>:
    1630: ff 25 ca 42 00 00            	jmp	qword ptr [rip + 0x42ca] # 0x5900
    1636: 68 05 00 00 00               	push	0x5
    163b: e9 90 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001640 <fclose@plt>:
    1640: ff 25 c2 42 00 00            	jmp	qword ptr [rip + 0x42c2] # 0x5908
    1646: 68 06 00 00 00               	push	0x6
    164b: e9 80 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001650 <_exit@plt>:
    1650: ff 25 ba 42 00 00            	jmp	qword ptr [rip + 0x42ba] # 0x5910
    1656: 68 07 00 00 00               	push	0x7
    165b: e9 70 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001660 <__stack_chk_fail@plt>:
    1660: ff 25 b2 42 00 00            	jmp	qword ptr [rip + 0x42b2] # 0x5918
    1666: 68 08 00 00 00               	push	0x8
    166b: e9 60 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001670 <__strlen_chk@plt>:
    1670: ff 25 aa 42 00 00            	jmp	qword ptr [rip + 0x42aa] # 0x5920
    1676: 68 09 00 00 00               	push	0x9
    167b: e9 50 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001680 <strcmp@plt>:
    1680: ff 25 a2 42 00 00            	jmp	qword ptr [rip + 0x42a2] # 0x5928
    1686: 68 0a 00 00 00               	push	0xa
    168b: e9 40 ff ff ff               	jmp	0x15d0 <.plt>

0000000000001690 <__memcpy_chk@plt>:
    1690: ff 25 9a 42 00 00            	jmp	qword ptr [rip + 0x429a] # 0x5930
    1696: 68 0b 00 00 00               	push	0xb
    169b: e9 30 ff ff ff               	jmp	0x15d0 <.plt>

00000000000016a0 <free@plt>:
    16a0: ff 25 92 42 00 00            	jmp	qword ptr [rip + 0x4292] # 0x5938
    16a6: 68 0c 00 00 00               	push	0xc
    16ab: e9 20 ff ff ff               	jmp	0x15d0 <.plt>
