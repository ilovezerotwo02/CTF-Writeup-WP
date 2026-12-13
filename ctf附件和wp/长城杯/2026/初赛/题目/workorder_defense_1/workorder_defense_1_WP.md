---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: workorder_defense_1
方向: 综合防御 / 应急响应（后门排查 · 凭据提取）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# workorder_defense_1 —— 提取持久化后门的凭据

- 解出队伍数：1105
- 系列环境与完整后门清单见 `..\..\workorder_defense_系列总览.md`

## 题目要求

> 云驰科技 IT 服务台系统被植入多条持久化后门。任务一：找出这些后门在**回调 C2 时使用的凭据**，格式：
> `flag{凭据}`

## 环境

| 项 | 值 |
|---|---|
| 应用 | Flask + Gunicorn + Nginx + SQLite（云驰科技 IT 服务台工单报修系统） |
| 站点根 | `/var/www/app` |
| 运行用户 | `appuser` |
| 关键目录 | `vendor/`、`bin/`、`utils/`、`nginx/conf.d/`、`exports/` |

## 后门清单

四处 C2 回调载荷，**同一编码、同一明文**：

1. `/home/appuser/.local/lib/python3.8/site-packages/usercustomize.py`
   —— `usercustomize` 是 Python 启动时自动 import 的钩子，**任何** `python3` 进程启动都会执行。
2. `/var/www/app/scheduler.py` —— root cron 每分钟跑一次。
3. `/var/www/app/bin/user_sync.py`
4. `/var/www/app/bin/cache_warm.sh`

四者都调用：

```python
codec.ccode_decode("uS4mPz6DnZt+JeURhBmJwANGI6ZP46OkMohuVc8L+UW9qhwKmJgz5/AfeFQumlA2zuMnDEz1")
```

## 定位与解码

```bash
# 1) 全局搜可疑编码特征
grep -rn "ccode_decode" /var/www/app /home/appuser 2>/dev/null

# 2) 找到 codec.py 的实现
find / -name 'codec.py' 2>/dev/null
```

`utils/codec.py`（等价还原）做的是多层可逆编码：base64 → 逐字节异或 → 减下标 → 再 base64 之类的组合，**无密钥**，直接把函数抄出来调用即可。

```python
import base64, sys
sys.path.insert(0, '/var/www/app')
from utils.codec import ccode_decode

print(ccode_decode("uS4mPz6DnZt+JeURhBmJwANGI6ZP46OkMohuVc8L+UW9qhwKmJgz5/AfeFQumlA2zuMnDEz1"))
# c3e8a91f-47b2-4c6d-a5e0-1f9b82d4e7c6
```

## 与 `NODE_TOKEN` 的关系

`config.py` 里还有一个看起来像 flag 的常量：

```python
NODE_TOKEN = codec.ccode_decode("jkRmp/PSR8Omobfh+amtO4NGBq+e3i83Y/ILV0jsRbXMxfMY")
# => c3e8a91f-47b2-4c6d-a5e0-1f9b82d4e7c6
```

**两者明文完全一致** —— 也就是说后门回调用的凭据就是站点自己的 `NODE_TOKEN`（后门作者从配置里读的）。这解释了为什么任务一这么容易：找到任意一处后门、抄出 `ccode_decode` 即可，不必解全部四处。

## Flag

```
flag{c3e8a91f-47b2-4c6d-a5e0-1f9b82d4e7c6}
```

## 要点

- `usercustomize.py` / `sitecustomize.py` 是 Python 最隐蔽的持久化位之一，因为它不在应用目录里，`grep /var/www` 找不到。
- `ccode_decode` 这类"自研编码"在应急场景里不要手推，直接 import 原函数 —— 前提是先确认它无副作用（本题无）。
- 四处后门同一凭据，说明是同一批投放；清理时必须四处全清，漏一处 `scheduler.py` 就会每分钟重新落地。

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
