---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: workorder_defense（系列总览）
方向: 综合防御 / 应急响应
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
  - https://github.com/CTF-Archives/CCB2026-Quals
抓取时间: 2026-12-13
完整度: 完整
---

# workorder_defense 系列总览

本文件是 `workorder_defense_1` / `_2` / `_3` 共用的环境、后门清单与凭据表。每题的具体任务与 flag 见对应目录。

- 解出队伍数：任务1 1105 / 任务2 943 / 任务3 762

## 环境

| 项 | 值 |
|---|---|
| 应用 | 云驰科技 IT 服务台工单报修系统 |
| 栈 | Flask + Gunicorn + Nginx + SQLite |
| 站点根 | `/var/www/app` |
| 运行用户 | `appuser` |
| 关键目录 | `vendor/`、`bin/`、`utils/`、`nginx/conf.d/`、`exports/`、`static/announce/` |

## 完整后门清单

| # | 位置 | 作用 | 触发 |
|---|---|---|---|
| 1 | `/home/appuser/.local/lib/python3.8/site-packages/usercustomize.py` | Python 启动钩子，任何 `python3` 进程都会执行 | 进程启动 |
| 2 | `/var/www/app/scheduler.py` | root cron 每分钟 | cron |
| 3 | `/var/www/app/bin/user_sync.py` | C2 载荷 | 被调度调用 |
| 4 | `/var/www/app/bin/cache_warm.sh` | C2 载荷 | 被调度调用 |
| 5 | `/var/www/app/vendor/edge.py` | 命令执行后门 | `/cdn/asset/<key>` + 头 `X-Cache-Key`/`X-Cache-Cmd` |
| 6 | `/var/www/app/vendor/archive_hook` | 765 KB 可疑 ELF | `dump_orders.py` 调用 |
| 7 | `~/.ssh/authorized_keys` | 3 个 ed25519 攻击者公钥 | SSH 直登 |
| 8 | `site_flags(console='on')` + `DEBUG=True` | 信息泄露 + Werkzeug console | 访问报错页 |
| 9 | `nginx/conf.d/` 额外 location | 内网转发 | Nginx reload |

1–4 号载荷同源，都调用：

```python
codec.ccode_decode("uS4mPz6DnZt+JeURhBmJwANGI6ZP46OkMohuVc8L+UW9qhwKmJgz5/AfeFQumlA2zuMnDEz1")
```

## 凭据表

| 常量 | 位置 | 值 |
|---|---|---|
| `NODE_TOKEN` | `config.py` | `codec.ccode_decode("jkRmp/PSR8Omobfh+amtO4NGBq+e3i83Y/ILV0jsRbXMxfMY")` = `c3e8a91f-47b2-4c6d-a5e0-1f9b82d4e7c6` |
| `SECRET_KEY` | `config.py` | `ticket@2024#cloudchi!sec` |
| `PASSWORD_SALT` | `config.py` | `cloudchi@ticket#salt-v1` |
| `CDN_TOKEN` | `utils/notify.py` | `pgAfP6ag62Cf08ag` |

后门回调使用的凭据与 `NODE_TOKEN` **明文相同** —— 见 `workorder_defense_1`。

## 入口漏洞：`/api/export` 命令注入

```
app.py /api/export
  → utils/workorder.py daochu_gongdan()
    → bin/export_orders.sh
      → bin/dump_orders.py (unquote → os.system)
```

绕过点：`guolv_mingzi()` 黑名单过滤 `$` `()`，但 `dump_orders.py` 在 sink 处先 `urllib.parse.unquote()`，`%24` 逃过过滤后才还原成 `$`。

注入痕迹：

```
orders$IFS$(touch${IFS}ck_7cuchstxfg).csv
orders$(mkdir${IFS}ck_xf6b96bl6h).csv
```

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
- 原仓库 https://github.com/CTF-Archives/CCB2026-Quals
