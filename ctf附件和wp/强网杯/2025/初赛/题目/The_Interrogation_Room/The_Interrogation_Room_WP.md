---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: The_Interrogation_Room
方向: Misc
来源: https://cn-sec.com/archives/4597026.html
抓取时间: 2026-12-13
完整度: 完整
---

# The_Interrogation_Room / Misc

## 题面
> Reminder:
> - Complete all rounds to get the flag (or a gift).
> - Any invalid token terminates the session.
> - Spaces must be added on both sides of '(' and ')'.

交互题：完成全部轮次拿 flag。任何非法 token 直接断连；`(` 和 `)` 两侧必须有空格。

## 分析

### 入口：PoW
连上去先要过工作量证明：给一个 `suffix` 和 `sha256(XXXX + suffix) == hash`，要求爆破 4 位 `[a-zA-Z0-9]`。Ginkgo 的 solver：

```python
def solve_pow(suffix, target):
    import hashlib, itertools, string
    alphabet = string.ascii_letters + string.digits
    for tup in itertools.product(alphabet, repeat=4):
        s = ''.join(tup)
        if hashlib.sha256((s + suffix).encode()).hexdigest() == target:
            return s
```

### 主体：25 轮「审讯」
过 PoW 后进入 25 轮。每轮服务端发 17 个问题，其中包含：
- 8 个形如 `S_i == 1` 的问句（直接问 secret 的第 i 位是否为 1）；
- 9 个奇偶校验问句（若干位的 XOR / 相等关系）。

答案里有 2 个是错的（噪声），所以不能照抄 8 个直接问句，必须把 17 个答案当 17 个比特，转成 1/0 序列，与 256 个可能的 8-bit secret 逐个比对，取**汉明距离最小**的那一个 —— 这是带噪声的线性码译码（等价最近码字）。

Ginkgo 的解法拆成三步：

1. `make_good_P()`：构造 9×8 的校验矩阵 P，要求最小汉明距离 `d_min >= 5`，这样 2 个错误可以被唯一纠正；
2. `build_parity_question(...)`：把校验行渲染成问句，用 `( S_a == S_b == ... )` 链式表达（注意题面要求 `(` `)` 两侧各留一个空格，否则被判非法 token 直接断开）；
3. `decode_ans(...)`：把收到的 YES/NO 序列化成 0/1，遍历 256 个 secret 取距离最小者。

### 关键坑
- `(` 和 `)` 两侧必须有空格，题面专门提醒；
- 任何格式不合法的 token 会立即断连，整个 25 轮要重来；
- 噪声答案位置未知，必须做纠错译码而不是简单多数表决。

## 脚本
`server.py`（题目给出，见附件目录，若已落地）、`solver.py`（PoW + 25 轮 parity 求解）。

## flag
公开题解未给出最终 flag 字符串（Ginkgo 的 WP 只贴了完整 solver 与交互过程）。

## 备注
- 赛中靶机：`39.106.45.153:24586`（Ginkgo WP 记录）。
