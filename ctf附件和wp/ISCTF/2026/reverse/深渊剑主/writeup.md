# ISCTF 2026 — Reverse「深渊剑主」Writeup

## Flag

```
ISCTF{r3v3rs3_th3_d4m4g3}
```

## 附件与工具

- `ISCTF-Boss-win32-x64(1).zip`（147 MB）：Electron 打包的 win32-x64 捕鱼游戏，核心是 `game/resources/app.asar`（1.27 MB）
- 工具：Python（`zipfile` 解外层包、自写 asar 头解析）
- 复现脚本：同目录 `solve.py`，用法 `python solve.py "ISCTF-Boss-win32-x64(1).zip"`，**不需要真的打 BOSS**

## 一、从哪里入手

`游戏说明.txt` 说「第 5 波出现最终 BOSS，90 秒内击破」，UI 里 BOSS 顶着「护盾 1000 · 免疫」。`main.js` 只是标准 Electron 壳（还关了 devTools、开了 sandbox），所以全部逻辑在 `asar_out/index.html` 里那一段 43 KB 的压缩 JS。

解 `app.asar`：格式为 `[uint32 4][uint32 pickle_size][uint32 json_len][JSON header][padding]`，之后按 header 里每个文件的 `offset/size` 拼接；文件起点 `8 + pickle_size = 1056`。解出 4 个文件：

```
index.html   56938
main.js        822
package.json   160
assets/boss.png 1210169
```

## 二、通关凭证其实是一段静态可逆的编码

HTML 里结算面板写着 `<div class="flag" id="flagText">ISCTF{...}</div>`，压缩 JS 中对应的赋值是：

```js
function fe(e){
  try{
    const t=atob(e);
    let a="";
    for(let e=0;e<t.length;e++)
      a+=String.fromCharCode(t.charCodeAt(e)^S.charCodeAt(e%S.length));
    return a
  }catch(e){ return "FLAG_DECODE_ERROR" }
}
function de(){
  ...
  n.flagText.textContent = fe(y);
  n.winScreen.classList.remove("hidden");
}
```

`de()` 是 BOSS 死亡 1.7 秒后调用的胜利结算。也就是说，屏幕上显示的 flag 完全由两个常量决定，与游戏过程无关：

```js
const p=5, v={damage:1}, m={hp:6e4,guard:1e3,limit:90,wave:5},
      y="ICAgICBJQgFAUR0AQDYHC0c5VgRfAgVcDg==",
      S="isctf2026boss", ...
```

- `y`：25 字节密文的 Base64；
- `S`：`"isctf2026boss"`，循环异或密钥。

复现：

```python
import base64
y = "ICAgICBJQgFAUR0AQDYHC0c5VgRfAgVcDg=="
S = "isctf2026boss"
t = base64.b64decode(y)          # 20 20 20 20 20 49 42 01 40 51 1d 00 40 36 07 0b 47 39 56 04 5f 02 05 5c 0e
print(bytes(c ^ ord(S[i % len(S)]) for i, c in enumerate(t)).decode())
# ISCTF{r3v3rs3_th3_d4m4g3}
```

## 三、题目真正的考点：「免疫」是怎么来的

flag 文本 `r3v3rs3_th3_d4m4g3` 正好点题。看伤害结算：

```js
function se(e,t){
  const a = v.damage;                       // 全局伤害，初始 1
  if (t.shield > 0 && a < t.guard) return  // 伤害 < 护盾值 1000 → "免疫"，直接 return
  t.shield > 0 && (t.shield=0, ...);        // 否则一发破盾
  t.hp -= a;                                // 之后每发只掉 a 点血
  t.hp <= 0 && ce();                        // 击破
}
```

`m = {hp:6e4, guard:1e3, limit:90}`：正常升级路线里 `v.damage` 永远远小于 1000，所以炮弹全部被「免疫」；即便破盾，60000 血按每发个位数伤害在 90 秒里也打不完。出题人的意图是让你**逆向并改写伤害值**（`v.damage` / `guard` / `hp`），即「reverse the damage」，而不是练操作。

不过拿 flag 不需要修改或运行游戏：`de()` 里的解码是纯静态常量运算。若想让客户端自己也显示，可用 DevTools / 改包把 `v.damage` 调到 ≥1000（或直接调用 `de()`），胜利面板就会写出同一串 flag。

## 小结

Electron 题的第一反应应该是先解 `app.asar`。本题把 flag 用「Base64 + 固定字符串循环异或」藏在前端常量里，护盾/血量只是叙事包装；静态还原 10 行代码即可，无需动态调试或真的打 90 秒 BOSS。
