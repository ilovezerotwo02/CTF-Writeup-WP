---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: S1mpleVM
方向: Reverse
来源: https://xia0ji233.github.io/2024/12/11/qwb2024_final_reverse
抓取时间: 2026-12-13
完整度: 完整
---

# S1mpleVM（Reverse · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Reverse 题。`./secret_box.exe quest` —— `quest` 作为命令行参数传入，
程序要求输入 **32 字节** passcode，校验通过即得 flag。

## 分析

虚拟机的核心入口是 `sub_140001D30`，`vmrun(char *input, char *vmcode)` 里：

- `v3 = *vmcode - 16` 是 opcode（机器码减 16 得指令号）；
- `v6 = vmcode + 1` 是 PC；
- 栈节点 16 字节：前 8 字节数据 + 后 8 字节 `next` 指针。

```c
struct LinkEntry {
    signed __int64 val;
    struct LinkEntry *next;
};
```

opcode 语义（逆向恢复）：`0` 取模（先弹出的作左操作数）、`1` push、`2` pop、`3` 乘、`4` 加、
`5` 输出（`sub_1400011B0("%c", v5)`）、`6` 取输入指针、`7` `(v28 >> v27) & 1`（右移取最低位，先弹出的作右操作数）、
`8` 异或、`9` 输入指针 +1、`10` return、`11` 减（先弹左）、`12` 除（先弹左）；
其余落到 `sub_1400011B0("WTF are u doinggg..."); exit(1)`。

## 利用 / 解题步骤

### 动态分析：自己复刻一台 VM

`quest` 就是一段 VM 字节码，直接读不懂。作者的做法是**按 opcode 表自己实现一个 `std::stack<int>` 版解释器**，
把 `quest` 喂进去跑，输出 log 观察栈的变化。

关键观察：每个输入字节取 8 位，每一位对应一个权值（第一个字节从低位到高位依次 `2 3 67 37 41 11 13 89`），
最后把所有被置位的权值相加，与目标值异或得到栈底的值，外层再判断返回值是否为 0 —— 本质是一组整数线性约束。

调试技巧：在异或 opcode 分支里 `fprintf(stderr, "%d,", reg2)`、在乘法分支打印权值，用 `2>out.txt` 收集，
就能把 256 项权值表和 32 项目标值全 dump 出来。

### 还原 passcode

有了权值表和目标值后逐字节暴力：`checkval(i, pos)` 固定第 i 个字节为 `0x20~0x7E` 里某个可打印字符，
看整体约束是否成立，成立就固定下来。最终 C 代码见下。

## 反调试（关键坑）

程序在 `main` 之前就通过 `initterm` 函数交叉引用 `First` 指针，调用了两个函数：

1. 一个把 `IsDebuggerPresent` 的地址写进全局 `qword_14002ED10`；
2. 另一个（`sub_140001190`）在判断「正在被调试」时，**改写 `quest` 文件本身**（FileName 用 key `0x69` 异或加密）。

后果：只要挂着调试器跑，VM 字节码就被改掉了，算出来的东西永远不对，而且现象极隐蔽 ——
只有对比文件的修改时间才会发现。绕过办法：用 xdbg 的反调试插件，或者直接改文件名让那段代码找不到目标文件。

## exp / 脚本

### vmrun 原始骨架（IDA 反编译）

```
__int64 __fastcall vmrun(char *input, char *vmcode)
{
 
  v2 = 0LL;
  v3 = *vmcode - 16;
  v5 = v48;
  v6 = vmcode + 1;
 while ( 2 )
  {
 switch ( v3 )
    {
 case 0u:
 if ( v2 )
        {
          v9 = v2;
          v2 = (signed int *)*((_QWORD *)v2 + 1);
          v7 = *v9;
 free(v9);
 if ( v2 )
          {
            v10 = v2;
            v2 = (signed int *)*((_QWORD *)v2 + 1);
            v8 = *v10;
 free(v10);
          }
 else
          {
            v8 = 0x80000000;
          }
        }
 else
        {
          v7 = 0x80000000;
          v8 = 0x80000000;
        }
        v11 = (signed int *)j__malloc_base(0x10uLL);
        *v11 = v7 % v8;
 goto LABEL_53;
 case 1u:
 
LABEL_53:
      *((_QWORD *)v11 + 1) = v2;
      v2 = v11;
    }
  }
}
```

### 恢复结构体后的完整 vmrun

```
__int64 __fastcall vmrun(char *input, char *vmcode)
{
  LinkEntry *v2; 
 unsigned int opcode; 
 unsigned int v5; 
 char *PC; 
 signed int v7; 
 signed int v8; 
 signed int *v9; 
 signed int *v10; 
  LinkEntry *v11; 
 int v12; 
  LinkEntry *v13; 
 unsigned int *v14; 
 unsigned int v15; 
 unsigned int v16; 
 unsigned int *v17; 
 unsigned int *v18; 
  LinkEntry *v19; 
 unsigned int v20; 
 unsigned int v21; 
 unsigned int *v22; 
 unsigned int *v23; 
 int v24; 
 int v25; 
  LinkEntry *v26; 
 int v27; 
 int v28; 
 signed int *v29; 
 int *v30; 
  LinkEntry *v31; 
 unsigned int v32; 
 unsigned int v33; 
 unsigned int *v34; 
 unsigned int *v35; 
  LinkEntry *v36; 
 unsigned int v37; 
 unsigned int v38; 
 unsigned int *v39; 
 unsigned int *v40; 
  LinkEntry *v41; 
 signed int v42; 
 signed int v43; 
 signed int *v44; 
 signed int *v45; 
 int v46; 
 unsigned int v48; 

  v2 = 0LL;
  opcode = *vmcode - 16;
  v5 = v48;
  PC = vmcode + 1;
 while ( 2 )
  {
 switch ( opcode )
    {
 case 0u:
 if ( v2 )
        {
          v9 = &v2->val;
          v2 = v2->next;
          v7 = *v9;
 free(v9);
 if ( v2 )
          {
            v10 = &v2->val;
            v2 = v2->next;
            v8 = *v10;
 free(v10);
          }
 else
          {
            v8 = 0x80000000;
          }
        }
 else
        {
          v7 = 0x80000000;
          v8 = 0x80000000;
        }
        v11 = (LinkEntry *)j__malloc_base(0x10uLL);
        v11->val = v7 % v8;
 goto LABEL_53;
 case 1u:
        v12 = *PC;
        v13 = (LinkEntry *)j__malloc_base(0x10uLL);
        ++PC;
        v13->next = v2;
        v2 = v13;
        v13->val = v12;
 goto LABEL_54;
 case 2u:
 if ( v2 )
        {
          v14 = (unsigned int *)v2;
          v2 = v2->next;
          v5 = *v14;
 free(v14);
        }
 else
        {
          v5 = 0x80000000;
        }
 goto LABEL_54;
 case 3u:
 if ( v2 )
        {
          v17 = (unsigned int *)v2;
          v2 = v2->next;
          v15 = *v17;
 free(v17);
 if ( v2 )
          {
            v18 = (unsigned int *)v2;
            v2 = v2->next;
            v16 = *v18;
 free(v18);
          }
 else
          {
            v16 = 0x80000000;
          }
        }
 else
        {
          v15 = 0x80000000;
          v16 = 0x80000000;
        }
        v19 = (LinkEntry *)j__malloc_base(0x10uLL);
        v19->next = v2;
        v2 = v19;
        v19->val = v15 * v16;
 goto LABEL_54;
 case 4u:
 if ( v2 )
        {
          v22 = (unsigned int *)v2;
          v2 = v2->next;
          v20 = *v22;
 free(v22);
 if ( v2 )
          {
            v23 = (unsigned int *)v2;
            v2 = v2->next;
            v21 = *v23;
 free(v23);
          }
 else
          {
            v21 = 0x80000000;
          }
        }
 else
        {
          v20 = 0x80000000;
          v21 = 0x80000000;
        }
        v11 = (LinkEntry *)j__malloc_base(0x10uLL);
        v24 = v21 + v20;
 goto LABEL_52;
 case 5u:
        sub_1400011B0("%c", v5);
 goto LABEL_54;
 case 6u:
        v25 = *input;
        v26 = (LinkEntry *)j__malloc_base(0x10uLL);
        v26->next = v2;
        v2 = v26;
        v26->val = v25;
 goto LABEL_54;
 case 7u:
 if ( v2 )
        {
          v29 = &v2->val;
          v2 = v2->next;
          v27 = *v29;
 free(v29);
 if ( v2 )
          {
            v30 = &v2->val;
            v2 = v2->next;
            v28 = *v30;
 free(v30);
          }
 else
          {
            v28 = 0x80000000;
          }
        }
 else
        {
          LOBYTE(v27) = 0;
          v28 = 0x80000000;
        }
        v31 = (LinkEntry *)j__malloc_base(0x10uLL);
        v31->next = v2;
        v2 = v31;
        v31->val = (v28 >> v27) & 1;
 goto LABEL_54;
 case 8u:
 if ( v2 )
        {
          v34 = (unsigned int *)v2;
          v2 = v2->next;
          v32 = *v34;
 free(v34);
 if ( v2 )
          {
            v35 = (unsigned int *)v2;
            v2 = v2->next;
            v33 = *v35;
 free(v35);
          }
 else
          {
            v33 = 0x80000000;
          }
        }
 else
        {
          v32 = 0x80000000;
          v33 = 0x80000000;
        }
        v36 = (LinkEntry *)j__malloc_base(0x10uLL);
        v36->next = v2;
        v2 = v36;
        v36->val = v32 ^ v33;
 goto LABEL_54;
 case 9u:
        ++input;
 goto LABEL_54;
 case 0xAu:
 return v5;
 case 0xBu:
 if ( v2 )
        {
          v39 = (unsigned int *)v2;
          v2 = v2->next;
          v37 = *v39;
 free(v39);
 if ( v2 )
          {
            v40 = (unsigned int *)v2;
            v2 = v2->next;
            v38 = *v40;
 free(v40);
          }
 else
          {
            v38 = 0x80000000;
          }
        }
 else
        {
          v37 = 0x80000000;
          v38 = 0x80000000;
        }
        v41 = (LinkEntry *)j__malloc_base(0x10uLL);
        v41->next = v2;
        v2 = v41;
        v41->val = v37 - v38;
 goto LABEL_54;
 case 0xCu:
 if ( v2 )
        {
          v44 = &v2->val;
          v2 = v2->next;
          v42 = *v44;
 free(v44);
 if ( v2 )
          {
            v45 = &v2->val;
            v2 = v2->next;
            v43 = *v45;
 free(v45);
          }
 else
          {
            v43 = 0x80000000;
          }
        }
 else
        {
          v42 = 0x80000000;
          v43 = 0x80000000;
        }
        v11 = (LinkEntry *)j__malloc_base(0x10uLL);
        v24 = v42 / v43;
LABEL_52:
        v11->val = v24;
LABEL_53:
        v11->next = v2;
        v2 = v11;
LABEL_54:
        v46 = *PC++;
        opcode = v46 - 16;
 if ( opcode <= 0xC )
 continue;
 goto LABEL_57;
 default:
LABEL_57:
        sub_1400011B0("WTF are u doinggg...");
 exit(1);
    }
  }
}
```

### 自实现的虚拟机（用于打印 log）

```
#include<stdio.h>
#include<unistd.h>
#include<stdlib.h>
#include<sys/types.h>
#include<sys/fcntl.h>
#include<stack>
std::stack<int>s;
char buffer[0x10000];
int getstackval(){
 int val=0x80000000;
 if(s.size()){
		val=s.top();
		s.pop();
	}
 return val;
}
void pushstackval(int val){
 printf("push val %d\n",val);
	s.push(val);
}
int main(){
 
 int fd=open("./quest",0);
 size_t ret=read(fd,buffer,0x10000);
 char *PC=buffer;
 int reg1,reg2,reg3;
 char input[]="flag{aaaaaaaaaaaaaaaaaaaaaaaaaa}";
 char *p=input;
 while(1){
 char opcode=*PC-0x10;
 char operand;
		PC++;
 
 switch (opcode) {
 case 0:
				reg2=getstackval();
				reg3=getstackval();
 pushstackval(reg2%reg3);
 printf("calc %d %% %d=%d",reg2,reg3,reg2%reg3);
 break;
 case 1:
				operand=*PC++;
 pushstackval(operand);
 break;
 case 2:
				reg1=getstackval();
 printf("pop %d to reg1\n",reg1);
 break;
 case 3:
				reg2=getstackval();
				reg3=getstackval();
 printf("calc %d*%d=%d\n",reg2,reg3,reg2*reg3);
 pushstackval(reg2*reg3);
 break;
 case 4:
				reg2=getstackval();
				reg3=getstackval();
 printf("calc %d+%d=%d\n",reg2,reg3,reg2+reg3);
 pushstackval(reg2+reg3);
 break;
 case 5:
 printf("output a char %c\n",reg1);
 break;
 case 6:
 printf("get %d input\n",p-input+1,*p);
 pushstackval(*p);
 break;
 case 7:
				reg3=getstackval();
				reg2=getstackval();
 printf("calc (%d>>%d)&1=%d\n",reg2,reg3,(reg2>>reg3)&1);
 pushstackval((reg2>>reg3)&1);
 
 break;
 case 8:
				reg2=getstackval();
				reg3=getstackval();
 printf("calc %d^%d=%d\n",reg2,reg3,reg2^reg3);
 pushstackval(reg2^reg3);
 break;
 case 9:
				p++;
 break;
 case 10:
 printf("retval=%d\n",reg1);
 return reg1;
 case 11:
				reg2=getstackval();
				reg3=getstackval();
 printf("calc %d-%d=%d\n",reg2,reg3,reg2-reg3);
 pushstackval(reg2-reg3);
 break;
 case 12:
				reg2=getstackval();
				reg3=getstackval();
 printf("calc %d/%d=%f\n",reg2,reg3,reg2/reg3);
 pushstackval(reg2/reg3);
 break;
 default:
 printf("invalid op");
 exit(0);
 break;
		}		
	}
}
```

### log 片段（栈值变化）

```
get 1 input
push val 102
push val 0
calc (102>>0)&1=0
push val 0
push val 2
calc 2*0=0
push val 0
get 1 input
push val 102
push val 1
calc (102>>1)&1=1
push val 1
push val 3
calc 3*1=3
push val 3
get 1 input
push val 102
push val 2
calc (102>>2)&1=1
push val 1
push val 67
calc 67*1=67
push val 67
get 1 input
push val 102
push val 3
calc (102>>3)&1=0
push val 0
push val 37
calc 37*0=0
push val 0
get 1 input
push val 102
push val 4
calc (102>>4)&1=0
push val 0
push val 41
calc 41*0=0
push val 0
get 1 input
push val 102
push val 5
calc (102>>5)&1=1
push val 1
push val 11
calc 11*1=11
push val 11
get 1 input
push val 102
push val 6
calc (102>>6)&1=1
push val 1
push val 13
calc 13*1=13
push val 13
get 1 input
push val 102
push val 7
calc (102>>7)&1=0
push val 0
push val 89
calc 89*0=0
push val 0
calc 0+13=13
push val 13
calc 13+11=24
push val 24
calc 24+0=24
push val 24
calc 24+0=24
push val 24
calc 24+67=91
push val 91
calc 91+3=94
push val 94
calc 94+0=94
push val 94
push val 70
calc 70^94=24
push val 24
get 2 input
push val 108
push val 0
calc (108>>0)&1=0
```

### 第一个输入字节对应的权值

```
2 3 67 37 41 11 13 89
```

### 还原 passcode 的最终 C 代码

```
#include<stdio.h>
char v[]={
2,3,67,37,41,11,13,89,2,3,67,5,7,47,61,29,2,67,37,7,43,11,13,31,97,3,41,73,11,13,53,29,97,67,3,11,43,13,47,83,67,5,37,71,7,11,89,29,2,3,5,11,13,83,53,61,2,3,7,71,43,83,29,31,7,73,11,13,53,89,29,31,2,3,5,37,7,43,13,61,2,5,7,43,11,13,53,89,5,7,73,43,11,13,59,31,3,5,73,41,43,13,83,89,2,7,71,11,43,13,29,61,2,5,7,11,13,79,47,83,3,67,37,5,73,11,13,61,2,67,5,7,71,11,13,61,67,3,5,37,43,11,13,61,2,3,37,7,71,41,11,29,3,5,41,11,43,47,53,29,2,3,7,71,43,13,47,79,2,3,5,37,11,43,13,79,97,67,5,37,7,41,11,61,3,71,7,43,11,79,53,61,2,3,71,73,11,13,61,31,97,2,3,67,5,11,13,83,2,3,5,37,7,41,11,53,2,3,73,43,11,13,53,61,2,67,3,37,7,11,47,59,2,37,5,73,13,47,53,59,2,67,71,73,41,11,13,89,2,3,67,37,73,11,43,59,};
char target[]={70,56,70,77,74,90,87,82,60,67,86,95,64,94,85,66,33,69,64,98,67,71,94,93,90,32,65,82,68,65,93,96,};
int checkval(int i,int pos){
 int sum=0;
 for(int j=0;j<8;j++){
		sum+=((i>>j)&1)*v[j+pos*8];
	}
 return sum;
}
int main(){
 for(size_t i=0;i<sizeof(target);i++){
 for(int j=0x20;j<127;j++){
 if(target[i]==checkval(j,i)){
 putchar(j);
 break;
			}
		}
	}
}
```

## flag

`flag` 为程序自身校验通过的 32 字节 passcode，原帖未贴明文；解法链完整可复现。
