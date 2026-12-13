---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: workorder_defense_2
方向: 综合防御 / 应急响应（代码审计 · 命令注入修复）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# workorder_defense_2 —— 修掉导出功能的命令注入

- 解出队伍数：943
- 系列环境见 `..\..\workorder_defense_系列总览.md`

## 题目要求

> 修复系统缺陷（攻击者正是靠它拿到 shell 的），让业务恢复正常。修好后 `/flag2` 会被写入。

## 漏洞链

```
app.py  /api/export
  → utils/workorder.py  daochu_gongdan()
    → bin/export_orders.sh
      → bin/dump_orders.py
```

调用栈关键点：

```python
# app.py
@app.route('/api/export')
def export():
    name = request.args.get('name', 'orders')
    return workorder.daochu_gongdan(name)

# utils/workorder.py
def daochu_gongdan(mingzi):
    safe = guolv_mingzi(mingzi)
    subprocess.run(['/var/www/app/bin/export_orders.sh', safe], ...)

def guolv_mingzi(s):
    # 黑名单：过滤 $ 与 ()
    for ch in ('$', '(', ')'):
        s = s.replace(ch, '')
    return s
```

黑名单过滤了 `$`、`()`，看起来能挡住 `$(cmd)`。但：

```python
# bin/dump_orders.py
def _hist_client(name):
    name = urllib.parse.unquote(name)   # <-- 这里又解一次 URL 编码
    ...
    os.system(f"mv exports/{name}")
```

`export_orders.sh` 把 `name` 传给 `dump_orders.py`，后者在做危险操作**之前**先 `unquote()`。于是 `%24` 在过滤阶段是字面量 `%24`（不含 `$`，黑名单不拦），进了 `dump_orders.py` 才变成 `$`，黑名单被完全绕过。

## 攻击者留下的痕迹

```bash
grep -rn 'IFS\|%24' /var/www/app/exports /var/log 2>/dev/null
```

```
orders$IFS$(touch${IFS}ck_7cuchstxfg).csv
orders$(mkdir${IFS}ck_xf6b96bl6h).csv
```

`${IFS}` 是 bash 内部字段分隔符，用来替代空格 —— 攻击者在规避对空格的过滤。

## 修复

三处都要改：

### 1. 白名单替代黑名单（`utils/workorder.py`）

```python
import re

def guolv_mingzi(s):
    safe = re.match(r'^[\w\-]+$', s or '')
    if not safe:
        return 'orders'          # 或抛 400
    return s[:64]                # 限长，防溢出/超长参数
```

白名单 `^[\w\-]+$` 只允许字母数字下划线连字符，`%`、`$`、`(`、空格全部拦掉 —— 从根上让 unquote 变成无害操作。

### 2. 断开二次解码（`bin/dump_orders.py`）

```python
def _hist_client(name):
    # name = urllib.parse.unquote(name)   # 注释掉
    if not re.match(r'^[\w\-]+$', name):
        raise ValueError('bad name')
    ...
```

即便上游漏了，这一层白名单也能兜住。

### 3. 不再走 shell（`utils/workorder.py`）

```python
subprocess.run(['/var/www/app/bin/export_orders.sh', safe], shell=False, check=True)
```

`export_orders.sh` 内部若用 `os.system` / `sh -c` 拼接，也要改成 `subprocess.run([...], shell=False)`。

### 4. 关掉调试信息泄露（`config.py`）

```python
DEBUG = False                      # 原为 True
site_flags(console='off')          # 原为 'on'
```

`DEBUG=True` + Werkzeug console 是攻击者拿到 shell 后落地的第二个入口，必须一并关掉。

## 验证

```bash
# 正常导出必须成功
curl -s "http://127.0.0.1/api/export?name=orders_202608" -o /dev/null -w "%{http_code}\n"

# 注入必须失效（不应生成任何 ck_* 文件）
curl -s "http://127.0.0.1/api/export?name=orders%24IFS%24%28touch%24IFS%20ck_test%29.csv"
ls /var/www/app/exports | grep ck_
# 期望：无输出
```

## Flag

```
flag{8d8c9d95-0ab1-411e-90fc-44a63b422618}
```

## 要点

- **黑名单 + 后续二次解码 = 必然绕过**。凡是"过滤一处、解码另一处"的链路，都要按数据流两端各设一次校验。
- `${IFS}` 是 shell 注入绕过空格过滤的标准技巧，看到它就知道对面在绕过滤而不是在直接执行。
- 修漏洞要顺着数据流改，`app.py` 加校验不如在 `dump_orders.py` 这个真正的 sink 上加。

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
