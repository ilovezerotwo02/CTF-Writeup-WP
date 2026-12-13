# ISCTF 2026 — Reverse「taffy的FridaGate」Writeup

## Flag

```
ISCTF{frida_hook_me_2026}
```

## 附件与工具

- `FridaGate.zip` → `FridaGate.apk`：只有 `classes.dex`(1060 B)、`classes2.dex`(7460 B)、`resources.arsc`、`res/drawable/taffy.jpg`、`AndroidManifest.xml`，**没有 so、没有 assets**
- 工具：jadx（反编译 dex）、Python（hashlib / 字典爆破 / JPEG 段解析）
- 复现脚本：同目录 `solve.py`，`python solve.py` 秒级跑出 flag 并复现「坏门」

## 一、`Gate.verify` 的状态机混淆

`MainActivity` 只做一件事：按钮点击 → `Gate.verify(input.getText().toString())`，成功显示「恭喜你喵，你找到taffy的flag了喵」。`Gate` 用 `switch (i)` 把控制流打散成状态编号：

```
49 → 114 → 25 → 38 → 91 → 99 → 77 → return
```

其中两个「不透明谓词」恒为真，是纯障眼法：

```java
static boolean opaqueEven(int x){ int v=(x*x)+x; return (v&1)==0; }   // x(x+1) 必为偶数
static boolean opaqueAlwaysTrue(int x){ return (x^x)+1==1; }           // 恒 true
```

所以 `case 49` 里 `opaqueEven(str.length()^85)` 永远为真，一定跳到 `114`。真正生效的约束只有：

| 门 | 条件 |
| --- | --- |
| 长度 | `str.length()==25 && bArr.length==25`（`INPUT_SIZE=24` 是没用到的诱饵常量） |
| 前缀 | `hasEnvelope`：前 6 字节 `ISCTF{` |
| 字符集 | `asciiGate`：全部 `0x20..0x7e` |
| `rollingCheck` | 结束条件 `(value ^ 167) == 112`，即 `value == 215` |
| `digestMatches` | `SHA-256(input) == decodeDigest()` |

`decodeDigest()` 把 32 字节常量逐字节异或 `DIGEST_XOR=92`：

```
ENCODED_DIGEST ^ 0x5c = 07f9dfe91dff514a6ca03210b9642d60385d5c437b273ec45b36674e531912d0
```

最终 `case 77` 要求 `i2==1`，而 `i2` 只由 `digestMatches` 置 1 —— 看起来必须找到这串哈希的原像。

## 二、先排除「flag 明文藏在别处」

- 两个 dex 的全部可打印字符串、resources.arsc、AndroidManifest、META-INF：只有 UI 文案与 `ISCTF{...}` 占位符，无 flag；
- `taffy.jpg`：解析全部 JPEG 段（APP0 / DQT / SOF0 / 4×DHT / SOS），EOI 紧贴文件尾，无附加数据；进一步手写 baseline Huffman 解码 19494 个 DCT 块，按 JSteg 的四种 LSB 取法导出比特流，均无 `ISCTF` / 文本；
- 对全部附件做单字节 XOR 扫描（`data[i:i+6]^k == "ISCTF{"`）：无隐藏明文。

结论：flag 就是 **25 字节的 SHA-256 原像**，只能靠猜短语空间。

## 三、字典爆破命中

用 Frida / CTF 常见 leetspeak 短词表（`frida / hook / me / 2026 / fr1d4 / g4t3 / h00k / bypass / …`），以 `_` 连接 1~4 个词，**按长度剪枝到 18**（`ISCTF{` + 18 + `}` = 25），逐个算 SHA-256。`solve.py` 只跑 5145 个候选就命中：

```
ISCTF{frida_hook_me_2026}
SHA-256 = 07f9dfe91dff514a6ca03210b9642d60385d5c437b273ec45b36674e531912d0  ✓
```

长度 25、前缀 `ISCTF{`、全可见 ASCII，全部满足前置门。

## 四、题眼：「总有一道门不太对劲」

按源码逐行复现 `rollingCheck`（`value` 初值 55，`cursor` 从 5 到 `len-2`，8 位循环左移 3，`stir()` 用 Java int 溢出语义），把正确 flag 喂进去：

```
final value = 170
要求        = 112 ^ 167 = 215
→ rollingCheck 返回 false
```

也就是说：**即使输入的是完全正确的 flag，`sha256` 门也能过，但 `rollingCheck` 这道门会把它挡下来**，应用永远显示「错误了喵」。原因是出题人故意把这道门的期望值写歪了（同时 `opaqueEven(guard)` 恒真使 `case 85` 的 `value ^= 165` 成为死代码，永远得不到 215）。这正是题面说的「有一道门不太对劲」以及「**并让应用接受它**」。

因此标准解法是用 Frida 动态绕过，任选其一：

```js
Java.perform(function () {
  var Gate = Java.use('ctf.fridagate.Gate');

  // 方案 A：把那道坏门改成永远通过
  Gate.rollingCheck.overload('[B').implementation = function (b) { return true; };

  // 方案 B：直接让校验通过（连哈希门一起绕）
  // Gate.verify.overload('java.lang.String').implementation = function (s) { return true; };
});
```

启动方式（需要 root 模拟器 / frida-server）：

```bash
frida -U -f ctf.fridagate -l hook.js --no-pause
```

hook 后在输入框填 `ISCTF{frida_hook_me_2026}`，应用即显示「恭喜你喵」。

## 五、验证

- `Gate.decodeDigest()` 的 32 字节目标与 flag 的 SHA-256 逐字节相同；
- 长度 25 与 `case 114` 一致，`hasEnvelope`/`asciiGate` 均通过；
- `rollingCheck` 复现值 170 ≠ 215，佐证必须借助 Frida 才能让 client 接受。

## 小结

这题把「静态能算出的 flag」和「动态才能通过的校验」拆开了：flag 本身是 SHA-256 原像，靠短语字典爆破得到；而客户端里有一道被故意写坏的 `rollingCheck`，导致正确 flag 也会被拒绝——题目真正想考的是用 Frida hook 把这道门补上。`INPUT_SIZE=24`、`i3/stir` 噪声变量、`candidate/noise/verdict` 等无用局部变量都是干扰项。
