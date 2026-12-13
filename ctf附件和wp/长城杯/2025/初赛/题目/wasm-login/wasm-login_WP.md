---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: wasm-login
方向: 逆向工程
来源: luoy.ing（落樱） https://luoy.ing/posts/ciscn-s19-quals-writeup/；moyuin.top https://moyuin.top/blog/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254；蚁景网安实验室 https://www.yijinglab.com/specialized/20260116083502
抓取时间: 2026-12-13
完整度: 完整
---

# wasm-login 逆向工程 Writeup

## 题面

> 某人本想在2025年12月第三个周末爆肝一个web安全登录demo，结果不仅搞到周一凌晨，他自己还忘了成功登录时的时间戳了，你能帮他找回来吗？
> 提交格式为flag{时间戳正确时的check值}。是一个大括号内为一个32位长的小写十六进制字符串。

## 公开题解

### 来源：luoy.ing（落樱）

> 原文：https://luoy.ing/posts/ciscn-s19-quals-writeup/

## [逆向工程] wasm-login

`.wasm.map` 没删，直接开浏览器把 TypeScript 代码扒下来。修改 `authenticate` 函数让 `timestamp` 为参数传入。

![Screenshot-20251228171107](https://luoy.ing/assets/CvAUWGn0_29JOCb.webp)

![Screenshot-20251228171212](https://luoy.ing/assets/Bdmu_lNU_Zelj0a.webp)

根据题目描述以及压缩包内文件的时间戳确定一个时间范围，然后爆破：

```
<script src="./build/crypto-js.js"></script>
<script type="module">
    import { authenticate } from "./build/debug.js";
    // const check = CryptoJS.MD5(JSON.stringify(data)).toString(CryptoJS.enc.Hex);
    // if (check.startsWith("ccaf33e3512e31f3")){
    //     resolve({ success: true });
    // }
    const start = new Date("2025-12-22T00:29:00+0800").getTime();
    const end = new Date("2025-12-22T01:06:10+0800").getTime();
    let i = start;

    while (i <= end) {
        if (i % 10000 === 0) console.log("Progress:", ((i - start) / (end - start) * 100).toFixed(2) + "%");
        const result = authenticate("admin", "admin", i.toString());
        const check = CryptoJS.MD5(JSON.stringify(JSON.parse(result))).toString(CryptoJS.enc.Hex);
        if (check.startsWith("ccaf33e3512e31f3")) {
            document.body.innerText = `Found! Timestamp: ${i}\nResult: ${check}`;
            console.log("Found!", i, result);
            break;
        }
        i++;
    }
</script>
```

![Screenshot-20251228171459](https://luoy.ing/assets/Czeytm_x_ZiiW6N.webp)

### 来源：moyuin.top

> 原文：https://moyuin.top/blog/

### Wasm-login

看源码先读了 index.html，发现服务器用 `CryptoJS.MD5(JSON.stringify(data))` 算 `check`，并要求它以 `ccaf33e3512e31f3` 开头；
因此目标变成“找到能让这个 MD5 前缀命中的 `authData`”。

确认 `authData` 由 WASM 生成：`authData` 来自 `authenticate(username, password)`，返回 JSON。直接在 Node 里调用 release.js 的 `authenticate()`，拿到结构：`{ username, password, signature }`，其中 `password/signature` 都是 Base64 风格字符串。

从源码映射还原算法：release.wasm.map 是 JSON source map，里面嵌了 AssemblyScript 源码。我从中抽取 `assembly/index.ts`，确认算法细节：
`timestamp = Date.now().toString()`（毫秒时间戳字符串）
`encodedPassword = encode(base64(passwordBytes))`（但用的是自定义字母表的 Base64）
`signature = HMAC-SHA256(message, secret=timestamp)`，且实现里有一个“非标准拼接顺序”（outer hash 的拼接顺序与常见 HMAC 不同）

在 Node 里复现 WASM 输出，缩小时间戳搜索范围，根据文件构建产物的修改时间（release.js 在 12-22 00:29

、`release.wasm` 在 00:57，时区 +0800），推断时间很可能落在这段区间内。

从而穷举毫秒时间戳，并命中前缀在 00:29

.000～00:57.999 的每个毫秒上，用复现的算法生成 `authData`，再算 `MD5(JSON.stringify(authData))`，筛选出以 `ccaf33e3512e31f3` 开头的结果；最终只命中 1 个时间戳。

最终把命中的时间戳 `1766334550699` 重新喂给 WASM `authenticate()`，再算 MD5，确认得到 `ccaf33e3512e31f36228f0b97ccbc8f1`。

```
#!/usr/bin/env node



/**

* Brute-force the millisecond timestamp used by WASM authenticate() so that

* MD5(JSON.stringify(authData)) starts with a given prefix.

*

* No dependencies. Works in default Node (CommonJS) without package.json.

*

* Examples:

* node solve.js

* node solve.js --prefix ccaf33e3512e31f3 --username admin --password admin

* node solve.js --start 2025-12-22T00:00:00+08:00 --end 2025-12-22T02:00:00+08:00

* node solve.js --start-ms 1766334548000 --end-ms 1766336236999

*/



const DEFAULT_PREFIX = "ccaf33e3512e31f3";



const CUSTOM_ALPHA = "NhR4UJ+z5qFGiTCaAIDYwZ0dLl6PEXKgostxuMv8rHBp3n9emjQf1cWb2/VkS7yO";

const STD_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";



function parseArgs(argv) {
    const args = {
        prefix: DEFAULT_PREFIX,
        username: "admin",
        password: "admin",
        startMs: null,
        endMs: null,
        printAuth: false,
        verifyWasm: true,
        progressEvery: 200_000,
    };

    for (let i = 2; i < argv.length; i++) {
        const a = argv[i];
        const next = () => {
            if (i + 1 >= argv.length) throw new Error(`Missing value for ${a}`);
            return argv[++i];
        };

        if (a === "--help" || a === "-h") {
            args.help = true;
        } else if (a === "--prefix") {
            args.prefix = next();
        } else if (a === "--username") {
            args.username = next();
        } else if (a === "--password") {
            args.password = next();
        } else if (a === "--start-ms") {
            args.startMs = Number(next());
        } else if (a === "--end-ms") {
            args.endMs = Number(next());
        } else if (a === "--start") {
            args.startMs = Date.parse(next());
        } else if (a === "--end") {
            args.endMs = Date.parse(next());
        } else if (a === "--print-auth") {
            args.printAuth = true;
        } else if (a === "--no-verify-wasm") {
            args.verifyWasm = false;
        } else if (a === "--progress-every") {
            args.progressEvery = Number(next());
        } else {
            throw new Error(`Unknown arg: ${a}`);
        }
    }

    if (args.help) return args;

    if (!Number.isFinite(args.startMs) || !Number.isFinite(args.endMs)) {
        // Fill defaults later from build artifact mtimes.
    } else {
        args.startMs = Math.trunc(args.startMs);
        args.endMs = Math.trunc(args.endMs);
    }

    if (!/^[0-9a-f]+$/.test(args.prefix)) {
        throw new Error(`--prefix must be lowercase hex, got: ${args.prefix}`);
    }

    return args;
}



function printHelp() {
    console.log(`Usage: node solve.js [options]\n\nOptions:\n --prefix <hex> Required MD5 prefix (default: ${DEFAULT_PREFIX})\n --username <u> Username (default: admin)\n --password <p> Password (default: admin)\n --start <iso> Start time (any Date.parse()-compatible string)\n --end <iso> End time (any Date.parse()-compatible string)\n --start-ms <n> Start epoch millis (overrides --start)\n --end-ms <n> End epoch millis (overrides --end)\n --print-auth Print authData JSON for the hit\n --no-verify-wasm Skip final WASM verification step\n --progress-every <n> Progress print interval in ms checked (default: 200000)\n -h, --help Show help\n\nDefaults:\n If start/end not provided, uses build artifact mtimes as window (release.js mtime .. release.wasm.map mtime).\n`);
}

function translateStdB64ToCustom(b64) {
    let out = "";
    for (let i = 0; i < b64.length; i++) {
        const ch = b64[i];
        if (ch === "=") {
            out += "=";
            continue;
        }
        const idx = STD_ALPHA.indexOf(ch);
        if (idx < 0) throw new Error(`Unexpected base64 char: ${ch}`);
        out += CUSTOM_ALPHA[idx];
    }
    return out;
}

function sha256(crypto, buf) {
    return crypto.createHash("sha256").update(buf).digest();
}

// Matches assembly/index.ts (note the nonstandard outer concat order: innerHash || opad)
function customHmacSha256(crypto, keyBytes, messageBytes) {
    const blockSize = 64;

    let paddedKey;
    if (keyBytes.length > blockSize) {
        const kh = sha256(crypto, keyBytes);
        paddedKey = Buffer.alloc(blockSize);
        kh.copy(paddedKey, 0);
    } else {
        paddedKey = Buffer.alloc(blockSize);
        keyBytes.copy(paddedKey, 0);
    }

    const ipad = Buffer.allocUnsafe(blockSize);
    const opad = Buffer.allocUnsafe(blockSize);
    for (let i = 0; i < blockSize; i++) {
        const b = paddedKey[i];
        ipad[i] = b ^ 0x76;
        opad[i] = b ^ 0x3c;
    }

    const inner = sha256(crypto, Buffer.concat([ipad, messageBytes]));
    const outer = sha256(crypto, Buffer.concat([inner, opad]));
    return outer;
}

function computeAuthData(crypto, username, password, timestampMs) {
    const encodedPassword = translateStdB64ToCustom(Buffer.from(password, "utf8").toString("base64"));
    const message = `{"username":"${username}","password":"${encodedPassword}"}`;

    const sigBytes = customHmacSha256(
        crypto,
        Buffer.from(String(timestampMs), "utf8"),
        Buffer.from(message, "utf8"),
    );
    const signature = translateStdB64ToCustom(sigBytes.toString("base64"));

    return { username, password: encodedPassword, signature };
}

function md5Hex(crypto, s) {
    return crypto.createHash("md5").update(s, "utf8").digest("hex");
}

function fmtLocal(ms) {
    return new Date(ms).toString();
}



async function main() {
    const args = parseArgs(process.argv);
    if (args.help) {
        printHelp();
        return;
    }

    const fs = await import("node:fs/promises");
    const path = await import("node:path");
    const crypto = await import("node:crypto");

    // Default window: build/release.js mtime .. build/release.wasm.map mtime
    if (!Number.isFinite(args.startMs) || !Number.isFinite(args.endMs)) {
        const base = process.cwd();
        const releaseJs = path.join(base, "build", "release.js");
        const releaseMap = path.join(base, "build", "release.wasm.map");

        const [stA, stB] = await Promise.all([fs.stat(releaseJs), fs.stat(releaseMap)]);

        const a = Math.trunc(stA.mtimeMs);
        const b = Math.trunc(stB.mtimeMs);
        args.startMs = Number.isFinite(args.startMs) ? args.startMs : a;
        args.endMs = Number.isFinite(args.endMs) ? args.endMs : b + 999;
    }

    if (!Number.isFinite(args.startMs) || !Number.isFinite(args.endMs)) {
        throw new Error("Invalid start/end; provide --start/--end or ensure build artifacts exist.");
    }
    if (args.endMs < args.startMs) {
        throw new Error(`end < start (${args.endMs} < ${args.startMs})`);
    }

    console.log(`Searching...`);
    console.log(` prefix: ${args.prefix}`);
    console.log(` user: ${args.username}`);
    console.log(` window: ${args.startMs} .. ${args.endMs}`);
    console.log(` local: ${fmtLocal(args.startMs)} .. ${fmtLocal(args.endMs)}`);

    const t0 = Date.now();
    let hit = null;

    for (let t = args.startMs; t <= args.endMs; t++) {
        const authData = computeAuthData(crypto, args.username, args.password, t);
        const json = JSON.stringify(authData);
        const check = md5Hex(crypto, json);

        if (check.startsWith(args.prefix)) {
            hit = { t, check, authData, json };
            break;
        }

        if (args.progressEvery > 0 && (t - args.startMs) % args.progressEvery === 0 && t !== args.startMs) {
            const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
            process.stdout.write(` progress t=${t} (${elapsed}s)\n`);
        }
    }

    if (!hit) {
        console.log("No hit found in the window.");
        process.exitCode = 2;
        return;
    }

    console.log("\nHIT!");
    console.log(` timestampMs: ${hit.t}`);
    console.log(` local: ${fmtLocal(hit.t)}`);
    console.log(` iso: ${new Date(hit.t).toISOString()}`);
    console.log(` check: {${hit.check}}`);

    if (args.printAuth) {
        console.log(` authData: ${hit.json}`);
    }

    if (args.verifyWasm) {
        const { authenticate } = await import("./build/release.js");
        const savedNow = Date.now;
        try {
            Date.now = () => hit.t;
            const wasmJson = authenticate(args.username, args.password);
            const wasmCheck = md5Hex(crypto, JSON.stringify(JSON.parse(wasmJson)));
            const ok = wasmCheck === hit.check;
            console.log(` verifyWasm: ${ok ? "OK" : "FAILED"}`);
            if (!ok) {
                console.log(` wasmCheck: {${wasmCheck}}`);
                console.log(` wasmAuth: ${wasmJson}`);
            }
        } finally {
            Date.now = savedNow;
        }
    }
}

main().catch(err => {
    console.error(err && err.stack ? err.stack : String(err));
    process.exitCode = 1;
});
```

`flag{ccaf33e3512e31f36228f0b97ccbc8f1}`

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *wasm-login*

> 某人本想在2025年12月第三个周末爆肝一个web安全登录demo，结果不仅搞到周一凌晨，他自己还忘了成功登录时的时间戳了，你能帮他找回来吗？
> 提交格式为flag{时间戳正确时的check值}。是一个大括号内为一个32位长的小写十六进制字符串。

**文件分析：**

| 文件 | 作用 |
| --- | --- |
| **index.html** | 它加载了release.js模块，并在表单提交时调用`authenticate(username, password)`函数。 |
| **release.js** | WebAssembly的胶水代码。它向WASM模块注入了`Date.now()`函数，这意味着认证逻辑内部依赖系统当前时间。 |
| **release.wasm.map** | 源码映射文件。通过分析该文件，发现WASM内部使用了`assembly/sha256.ts`和`assembly/base64.ts`，说明`authenticate`函数返回的可能是经过哈希和Base64编码后的JSON字符串。 |

**校验流程：**
根据**index.html**中的`simulateServerRequest`函数：

1. 用户输入用户名和密码（测试账号为`admin`/`admin`）。
2. 调用`authenticate`，WASM 内部获取当前毫秒级时间戳。
3. 返回一个字符串`authData`。
4. 执行`CryptoJS.MD5(JSON.stringify(authData)).toString()`。
5. 如果MD5值以`ccaf33e3512e31f3`开头，则认为登录成功。

**时间范围：**
2025年12月的日历显示：

- 12月1日为周一。
- 第三个周末为12月20日（周六）和12月21日（周日）。
- 周一凌晨即为2025-12-22 00:00:00之后的时间段。
- 对应的时间戳起点约为：`1734796800000`(ms)。

由于`authenticate`函数的行为取决于`Date.now()`的返回值，我们可以编写脚本通过劫持`globalThis.Date.now`来模拟时间流逝，对该时间段内的每一毫秒进行暴力破解，直到生成的MD5匹配目标前缀。

```
#确保在包含release.js和release.wasm的目录下运行该脚本，并使用.mjs后缀以支持ES模块。
import crypto from 'node:crypto';
import { authenticate } from './release.js';

const start = new Date('2025-12-22T00:00:00').getTime();
const end   = new Date('2025-12-22T06:00:00').getTime();

console.log(
    `开始爆破时间戳区间：` +
    `[${new Date(start).toLocaleString()}] -> ` +
    `[${new Date(end).toLocaleString()}]`
);

for (let ts = start; ts <= end; ts++) {

    globalThis.Date.now = () => ts;

    try {
        const result = authenticate('admin', 'admin');

        const obj = JSON.parse(result);
        const json = JSON.stringify(obj);
        const md5 = crypto.createHash('md5').update(json).digest('hex');

        if (md5.startsWith('ccaf33e3512e31f3')) {
            console.log('\n命中目标时间戳');
            console.log('timestamp(ms):', ts);
            console.log('对应时间:', new Date(ts).toLocaleString());
            console.log('check(md5):', md5);
            console.log(`flag{${md5}}`);
            process.exit(0);
        }
    } catch (_) {
    }
    if (ts % 100000 === 0) {
        process.stdout.write('.');
    }
}
console.log('\n没找到扩大区间');

#flag{ccaf33e3512e31f36228f0b97ccbc8f1}
```

### 来源：蚁景网安实验室

> 原文：https://www.yijinglab.com/specialized/20260116083502

## 3.1 wasm-login

需要一个工具 [wasm2wat](https://github.com/WebAssembly/wabt)

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/35774239-d5ce-4bd7-9376-2833e7107690.png)

截取一部分release.wat的代码出来

```
(data (;42;) (i32.const 4296) "\02\00\00\00\1a\00\00\00{\00\22\00u\00s\00e\00r\00n\00a\00m\00e\00\22\00:\00\22")(data (;44;) (i32.const 4344) "\02\00\00\00\1c\00\00\00\22\00,\00\22\00p\00a\00s\00s\00w\00o\00r\00d\00\22\00:\00\22")(data (;53;) (i32.const 4584) "\02\00\00\00\1e\00\00\00\22\00,\00\22\00s\00i\00g\00n\00a\00t\00u\00r\00e\00\22\00:\00\22")(data (;27;) (i32.const 2328) "\02\00\00\00\80\00\00\00N\00h\00R\004\00U\00J\00+\00z\005\00q\00F\00G\00i\00T\00C\00a\00A\00I\00D\00Y\00w\00Z\000\00d\00L\00l\006\00P\00E\00X\00K\00g\00o\00s\00t\00x\00u\00M\00v\008\00r\00H\00B\00p\003\00n\009\00e\00m\00j\00Q\00f\001\00c\00W\00b\002\00/\00V\00k\00S\007\00y\00O")
```

可以看到这里有username password signature NhR4UJ+z5qFGiTCaAIDYwZ0dLl6PEXKgostxuMv8HBp3n9emjQf1cWb2/VkS7yO(这应该是张自定义的base64码表)

可以看出来这个程序在后台拼凑一个 JSON 字符串，包含用户名、密码和某个签名

username和password已经在题目给的index.html中找到

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/6874a6c3-9c63-4086-906b-dd0b64d50549.png)

而index.html中还发现md5的开头部分

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/fafb74db-f126-4d22-b82a-40a24ca75480.png)

```
const check = CryptoJS.MD5(JSON.stringify(data)).toString(CryptoJS.enc.Hex);
```

- **JSON.stringify(data)**: 这一步是把传进来的数据，比如包含用户名、密码、签名的对象变成一个字符串
- **CryptoJS.MD5(...)**: 对这个字符串进行 **MD5 哈希计算**
- **.toString(CryptoJS.enc.Hex)**: 把计算结果转换成 **十六进制字符串**
- **结论**：变量 check 的值就是一个 **MD5 哈希字符串**

```
if (check.startsWith("ccaf33e3512e31f3")){    resolve({ success: true });}
```

- **startsWith("...")**: 这是 JavaScript 的字符串方法，意思是判断字符串是否以指定的子字符串开头
- **resolve({ success: true })**: 只有当条件成立，返回 true时，服务器才会告诉前端验证通过或登录成功

通过上面的代码，可以得出以下逻辑链条：

1. **目标**：让函数返回 success: true
2. **条件**：check 变量必须以 "ccaf33e3512e31f3" 开头
3. **check 的本质**：它是输入数据的 MD5 值
4. **结论**：需要找到一个输入数据，包含正确的时间戳，使得它的 **MD5 值的前 16 位** 正好是 ccaf33e3512e31f3

接着看程序的常量

```
 if  ;; label = @1      i32.const 1779033703      global.set 1      i32.const -1150833019      global.set 2      ...
```

- 把这些数字转成十六进制：

  - 1779033703 -> 0x6a09e667
  - -1150833019 -> 0xbb67ae85
- **去搜索引擎搜这些十六进制数**，就会知道**这是 SHA-256 的标准初始常量**

程序使用了 SHA-256 加密。结合 func 33 里的 xor 118 和 xor 60，这正是 **HMAC-SHA256**

因为xor 常量 118 (0x76) 和 60 (0x3c)，这是 **HMAC** 算法中 ipad 和 opad 的典型特征

而根据题目内容

```
题目内容：某人本想在2025年12月第三个周末爆肝一个web安全登录demo，结果不仅搞到周一凌晨，他自己还忘了成功登录时的时间戳了，你能帮他找回来吗？​提交格式为flag{时间戳正确时的check值}。是一个大括号内为一个32位长的小写十六进制字符串
```

题目说：**2025年12月第三个周末，一直搞到周一凌晨。**

2025年12月21日（周日），22日（周一）

- 2025-12-22 00:00:00 -> 1766332800000
- 2025-12-22 02:00:00 -> 1766340000000

所以范围大概就在这中间

```
import hashlibfrom datetime import datetime, timezone, timedelta​class CryptoEngine:    """内部安全引擎 - 负责令牌生成与校验"""    def __init__(self):        # 混淆过的映射表        self._alphabet = "NhR4UJ+z5qFGiTCaAIDYwZ0dLl6PEXKgostxuMv8rHBp3n9emjQf1cWb2/VkS7yO"        self._user_info = ("admin", "admin")        self._goal_prefix = "ccaf33e3512e31f3"​    def _transform(self, data: bytes) -> str:        """核心编码逻辑：自定义位流映射"""        out = []        val, bits = 0, 0        for byte in data:            val = (val << 8) | byte            bits += 8            while bits >= 6:                bits -= 6                out.append(self._alphabet[(val >> bits) & 0x3F])                if bits > 0:            out.append(self._alphabet[(val << (6 - bits)) & 0x3F])                    res = "".join(out)        # 补齐长度        return res + ("=" * ((4 - len(res) % 4) % 4))​    def check_sequence(self, tick: int) -> str:        """计算特定时间戳下的认证指纹"""        u, p = self._user_info        # 预处理密码编码        p_enc = self._transform(p.encode('latin-1'))                # 构造原始载荷        payload = '{"username":"%s","password":"%s"}' % (u, p_enc)        raw_msg = payload.encode('utf-8')​        # 密钥派生 (Key Derivation)        seed = str(tick).encode()        key_block = hashlib.sha256(seed).digest() if len(seed) > 64 else seed        key_block = key_block.ljust(64, b'\x00')​        # 这里的 118(0x76) 和 60(0x3C) 是原始逻辑的特征常数        p1 = bytes([b ^ 118 for b in key_block])        p2 = bytes([b ^ 60 for b in key_block])​        # 嵌套哈希架构 (注意：这是非标准的哈希顺序 inner + opad)        mid_hash = hashlib.sha256(p1 + raw_msg).digest()        final_sig = self._transform(hashlib.sha256(mid_hash + p2).digest())​        # 生成最终校验体        full_body = '{"username":"%s","password":"%s","signature":"%s"}' % (u, p_enc, final_sig)        return hashlib.md5(full_body.encode()).hexdigest()​    def run_audit(self):        """执行扫描任务"""        # 时间范围定义        tz = timezone(timedelta(hours=8))        t_start = int(datetime(2025, 12, 22, 0, 0, tzinfo=tz).timestamp() * 1000)        t_end = int(datetime(2025, 12, 22, 6, 0, tzinfo=tz).timestamp() * 1000)​        print(f"[*] Task started: scanning range {t_start} -> {t_end}")                total = t_end - t_start        for current_ts in range(t_start, t_end + 1):            token = self.check_sequence(current_ts)                        if token.startswith(self._goal_prefix):                print(f"\n[+] Match discovered at index: {current_ts}")                print(f"[+] Final Flag: flag{{{token}}}")                return​            if current_ts % 100000 == 0:                progress = (current_ts - t_start) / total * 100                print(f"[*] Processing... {progress:.1f}%", end='\r')​if __name__ == "__main__":    engine = CryptoEngine()    engine.run_audit()
```

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/3faf5036-64bc-4a14-adca-4c9fe807931b.png)

