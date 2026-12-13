---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: SecretVault
方向: Web
来源: https://www.cnblogs.com/LAMENTXU/articles/19156437, https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/, https://blog.wm-team.cn/index.php/archives/87/, https://cn-sec.com/archives/4597026.html
抓取时间: 2026-12-13
完整度: 完整
---

# SecretVault / Web

## 题面
> 小明最近注册了很多网络平台账号，为了让账号使用不同的强密码，小明自己动手实现了一套非常"安全"的密码存储系统 -- SecretVault，但是健忘的小明没记住主密码，你能帮他找找吗

## 分析

### 1. 架构：Go 鉴权代理 + Flask 应用
- Go 服务监听 **5555**，作为 Authorizer 中间件；
- Flask 应用监听 5000（docker 内部实际是 5555 → 5000 转发）；
- Go 侧流程：用 JWT 验证用户，提出 uid，然后
```go
req.Header.Del("Authorization")
req.Header.Del("X-User")
req.Header.Del("X-Forwarded-For")
req.Header.Del("Cookie")
req.Header.Set("X-User", uid)      // uid 为空时设为 "anonymous"
```
- Flask 侧：
```python
def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        uid = request.headers.get('X-User', '0')
        if uid == 'anonymous':
            abort(401)
        ...
```
`uid == 0` 就是 admin（`User(id=0, username='admin', ...)`）。

### 2. 关键：让 Flask 收到的请求里**没有** `X-User`
Flask 侧 `request.headers.get('X-User', '0')` 的默认值就是 `'0'` —— 只要 header 不存在，拿到的就是 `'0'` = admin。

而 Go 的 `req.Header.Set("X-User", uid)` 一定会设上，所以正面打不进去。突破口在 **HTTP/1.1 的 hop-by-hop header 语义**：

```http
Connection: close, X-User
```

`Connection` 头里列出的 header 名是**逐跳（hop-by-hop）**的，代理/中间件在转发前必须把它们删掉。Go 的 `net/http` 在某个版本起会按 `Connection` 值处理这类 header（或至少某些中间件实现会），于是：
- Go 侧处理完，`X-User` 因为被列在 `Connection` 里而被清掉；
- 到 Flask 时 header 已不存在 → `get('X-User', '0')` 返回 `'0'` → **admin**。

### 3. 拿 flag
带着 admin 身份访问 `/dashboard`，页面直接显示明文 flag。

原始请求（LAMENTXU 记录）：
```
Host: 39.106.47.249:33002
Cookie: session=...; token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Connection: close, X-User
```

### 4. 多个队伍的等价写法
- W&M：「用 `Connection: close, X-User` 头使 `req.Header.Set("X-User","anonymous")` 不被转发」；
- Ginkgo：「完全信任客户端 `X-User`；用 `Connection: close,X-User` 头注入，让后端认为 X-User 也需关闭 → 收到未初始化的 `X-User:0`」；
- Polaris 同样用了 `Connection: close, X-User`。

注意：Ginkgo 描述为「收到未初始化的 X-User:0」，LAMENTXU 描述为「X-User 被置空 → int 失败」，措辞不同但落地效果一致（最终 uid=0 = admin）。

## 脚本
`exp.sh`（curl 一行）。

## flag
```
flag{698d8138-f41d-4f03-9301-3b37f0b2dd7b}
```

## 备注
- 这是「HTTP 头部语义被误用」的经典题：`Connection` 里列出的 header 名在某些实现里会导致该 header 被丢弃。
- 附件 `SecretVaulttar_....tar.gz`（63,299 字节）里有完整 `app.py`（250+ 行，Flask + `cryptography.fernet` + `requests`）与 `main.go`。
