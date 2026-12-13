---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: ABabyChal
方向: Reverse
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# ABabyChal / Reverse

## 题面
> 一个简单的挑战
> flag长度38，md5为7a2028696ca643a57ddeda6642f781ae

## 附件构成
- `ark_js_vm`（30,880 字节）：VM 解释器二进制；
- `chal.abc`（6,168 字节）：**ArkCompiler 字节码**（HarmonyOS/OpenHarmony 的 `.abc` 格式）；
- `libark_jsruntime.so`（41,186,352 字节）：ArkTS/JS 运行时；
- `run.sh`：启动脚本。

## 分析
**公开题解未检索到。**

已知线索：
- `.abc` 是 ArkCompiler bytecode（OpenHarmony `arkcompiler_ets_runtime` 的产物），需要 `ark_disasm` / `ark_js_vm` 反汇编；
- 题目给出 flag 长度 38 与 md5 `7a2028696ca643a57ddeda6642f781ae`，说明预期解是「还原校验逻辑 → 求解 → 用 md5 校验」；
- 38 字符且 md5 已知，若是纯变换可直接爆破/反向；若是哈希校验则只能靠 md5 反查（38 字符无法在线查，必须真解）。

## 待补
- 用 `ark_disasm` 反汇编 `chal.abc`，定位校验函数；
- 判断校验是逐字符变换还是密码学哈希；
- 若为 md5 哈希，则该题必须真正逆出算法（38 字符不可爆破）。
