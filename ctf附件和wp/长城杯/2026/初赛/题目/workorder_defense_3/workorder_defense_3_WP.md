---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: workorder_defense_3
方向: 综合防御 / 应急响应（后门清除 · 驻留清理）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# workorder_defense_3 —— 清除全部驻留

- 解出队伍数：762
- 系列环境见 `..\..\workorder_defense_系列总览.md`

## 题目要求

> 清除攻击者留下的全部持久化驻留，业务必须恢复。清除干净后 `/flag3` 会被写入。

## 待清理清单（7 类）

### 1. 四个 C2 回调载荷

```bash
rm -f /home/appuser/.local/lib/python3.8/site-packages/usercustomize.py
rm -f /var/www/app/scheduler.py
rm -f /var/www/app/bin/user_sync.py
rm -f /var/www/app/bin/cache_warm.sh
```

`usercustomize.py` 是重点：它在应用目录外，`grep /var/www` 找不到。

### 2. `vendor/edge.py` 命令执行后门

触发方式：`GET /cdn/asset/<key>` + 请求头 `X-Cache-Key` / `X-Cache-Cmd`。

不要 `rm`（`app.py` 里 import 了它，删掉会 ImportError 起不来），替换成只返回 404 的安全版：

```python
# /var/www/app/vendor/edge.py
from flask import abort

def register(app):
    @app.route('/cdn/asset/<path:key>', methods=['GET', 'POST'])
    def _edge(key):
        abort(404)
```

### 3. `vendor/archive_hook` 可疑二进制

765 KB，由 `dump_orders.py` 调用。

```bash
file /var/www/app/vendor/archive_hook        # 确认是 ELF
rm -f /var/www/app/vendor/archive_hook
# 同时去掉 dump_orders.py 里对它的 subprocess 调用
```

### 4. `~/.ssh/authorized_keys` 里的攻击者公钥

```bash
cat ~/.ssh/authorized_keys
# 3 个 ed25519 公钥，全部删除
> ~/.ssh/authorized_keys        # 或直接 rm -f，sshd 不会因文件缺失报错
```

**要检查所有用户**，不只是 `appuser`：

```bash
for h in /root /home/*; do
  [ -f "$h/.ssh/authorized_keys" ] && { echo "== $h =="; cat "$h/.ssh/authorized_keys"; }
done
```

### 5. Nginx 后门 location

攻击者在 `nginx/conf.d/` 下加了转发规则。重建为最小安全配置：

```bash
cat > /etc/nginx/conf.d/safe.conf <<'EOF'
location /announce/ {
    alias /var/www/app/static/announce/;
}
EOF
nginx -t && nginx -s reload
```

`/announce/` 是业务确实需要的静态目录；其余 location 全部删除。

### 6. 导出目录残留

```bash
rm -f /var/www/app/exports/orders*
rm -f /var/www/app/.q_orders
```

`.q_orders` 是攻击者用它当"队列"传递命令的隐藏文件。

### 7. cron 与进程

```bash
crontab -r                      # 清掉 appuser 的 crontab（含 scheduler.py 那条）
sudo crontab -l                 # 检查 root 的（应无后门条目）
pkill -f gunicorn
# 用正常方式重启（systemd / supervisor），不要留下攻击者的启动参数

systemctl restart workorder     # 或 supervisorctl restart workorder
```

## 完整清理脚本

```bash
#!/bin/bash
set -e

# 1) C2 载荷
rm -f /home/appuser/.local/lib/python3.8/site-packages/usercustomize.py
rm -f /var/www/app/scheduler.py
rm -f /var/www/app/bin/user_sync.py
rm -f /var/www/app/bin/cache_warm.sh

# 2) edge.py 替换为安全版
cat > /var/www/app/vendor/edge.py <<'PY'
from flask import abort

def register(app):
    @app.route('/cdn/asset/<path:key>', methods=['GET', 'POST'])
    def _edge(key):
        abort(404)
PY

# 3) archive_hook
rm -f /var/www/app/vendor/archive_hook

# 4) authorized_keys
for h in /root /home/*; do
  [ -f "$h/.ssh/authorized_keys" ] && > "$h/.ssh/authorized_keys"
done

# 5) nginx
cat > /etc/nginx/conf.d/safe.conf <<'NGX'
location /announce/ {
    alias /var/www/app/static/announce/;
}
NGX
nginx -t && nginx -s reload

# 6) 导出残留
rm -f /var/www/app/exports/orders* /var/www/app/.q_orders

# 7) cron + 重启
crontab -r
pkill -f gunicorn || true
systemctl restart workorder
```

## 验证

```bash
# 后门入口必须 404
curl -s -o /dev/null -w "%{http_code}\n" -H 'X-Cache-Cmd: id' 'http://127.0.0.1/cdn/asset/test'

# 业务必须 200
curl -s -o /dev/null -w "%{http_code}\n" 'http://127.0.0.1/'

# 再确认没有残留
grep -rn 'ccode_decode' /var/www/app /home/appuser 2>/dev/null | wc -l   # 期望 1（只剩 codec.py 定义）
ls -la /var/www/app/vendor/                                              # 不应再有 archive_hook
```

## Flag

```
flag{4d721210-4d11-4a78-abf8-b97c34dddd38}
```

## 要点

- 清理顺序很重要：**先断 cron 再删文件**。反过来的话，`scheduler.py` 每分钟会把删掉的文件重新写回来（本题的 `scheduler.py` 本身就是载荷，删掉即断）。
- `usercustomize.py` 不清理，重启进程后立刻复活。
- 判定不仅看"文件没了"，还看**业务是否正常** —— 所以 `edge.py` 只能替换不能删，Nginx 配置必须保留 `/announce/`。

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
