---
赛事: 第三届「长城杯」网数智安全大赛（防护赛）· 第十九届 CISCN 创新实践能力赛 · 总决赛
年份: 2026
阶段: 决赛
题目: QLwist
方向: Web / Node.js vm 逃逸
来源: http://c1oudfl0w0.github.io/blog/2026/04/28/CCB-3rd-决赛
抓取时间: 2026-12-13
完整度: 摘要
---

# QLwist（第三届长城杯总决赛 · 2026-04-28）

> 说明：作者**未解出**，本篇记录的是完整源码分析与全部限制条件，以及作者判断的最终
> 利用点（vm 逃逸）。属"已深入但未打通"，如实记录，不臆造解法。

附件 `QLwist.zip`（内含 `server.js`），Node.js Express 应用。

## 一、目标接口

```javascript
app.post('/admin/super/evaluate', requireRole('super_admin'), (req, res) => {
  const { expression } = req.body;
  if (typeof expression !== 'string' || expression.length > 4096) {
    return res.status(400).json({ error: 'Invalid expression' });
  }

  if (!validateExpression(expression)) {
    return res.status(400).json({ error: 'Expression contains disallowed identifiers' });
  }

  const ctx = { result: undefined, Math, JSON };
  const _p = globalThis.process;
  const _b = globalThis.Buffer;
  delete globalThis.process;
  delete globalThis.Buffer;

  let value;
  try {
    vm.runInNewContext(
      `result = (() => { ${expression} })()`,
      ctx,
      { timeout: 2000 },
    );
    value = String(ctx.result ?? '');
  } catch (e) {
    value = `Error: ${e.message}`;
  } finally {
    globalThis.process = _p;
    globalThis.Buffer = _b;
  }

  return res.json({ value });
});
```

## 二、沙箱限制清单

| 限制 | 内容 |
|---|---|
| 权限 | 必须 `super_admin`（`requireRole('super_admin')`） |
| 类型 | `expression` 必须是 string |
| 长度 | ≤ 4096 |
| 关键字黑名单 | `require`, `exec`, `spawn`, `child`, `process`, `module`, `binding`, `dlopen`, `global`, `import`（`validateExpression` 逐个匹配） |
| 全局删除 | 执行前 `delete globalThis.process; delete globalThis.Buffer`，finally 恢复 |
| 上下文 | `ctx = { result: undefined, Math, JSON }`，**注意 `Math` 和 `JSON` 是真实对象，不是冻结副本** |
| 超时 | `vm.runInNewContext` 的 `timeout: 2000` |
| 包裹 | `result = (() => { <expression> })()`，即表达式被放进**箭头函数体** |

## 三、作者的思路与卡点

1. **入口权限**：`requireRole('super_admin')` 用的是下面这个 token 校验：

```javascript
function authMiddleware(req, _res, next) {
  const header = req.headers['authorization'] || '';
  const token  = header.replace(/^Bearer\s+/i, '').trim()
              || req.cookies?.token;
  req.user = token ? verifyToken(token) : null;
  next();
}
```

   即 **`Authorization: Bearer <t>` 或 cookie `token`** 二选一。

2. **SSRF 线索**：另有 `/api/link-check` 可以打 `/graphql`。但 `graphql` 的 schema 被 ban，
   作者不知道如何从 GraphQL 侧泄露信息。

3. **最终利用点判定**：`vm.runInNewContext` 的**逃逸**。`Math` / `JSON` 是宿主对象，
   通过它们可以摸到宿主原型链。但因为：
   - `process`、`Buffer` 在执行期间被 `delete`；
   - `require`、`exec`、`spawn`、`module` 等关键字被过滤；
   - 长度只有 4096；

   作者的尝试没有成功。原文写「最终利用点是 vm 逃逸」，未给出可用 payload。

## 四、可确认的缺口（供后续研究）

以下是从源码直接读出的、**作者未尝试完**的方向（仍属推测，非已解）：

1. 关键字过滤是**字符串级**匹配，`\u0072equire` / `\x72equire` 之类转义在 JS 词法层
   会先解码 —— 取决于 `validateExpression` 是在原串上匹配还是解码后匹配（原文未贴
   该函数实现，无法确认）。
2. `delete globalThis.process` 只删全局引用，**已存在于闭包/原型链上的引用不受影响**；
   若 `vm.runInNewContext` 的 `ctx` 里任何对象能回溯到宿主 realm（`Math`/`JSON` 是宿主对象，
   其 `constructor.constructor` 即 `Function`），则 `Function('return process')()` 可绕开
   关键字过滤（不含被 ban 的 `process` 字面量，需用 `\u` 拼写）。
3. `timeout: 2000` 只对**同步执行**生效，异步/微任务（`Promise`）不受约束，可用来逃逸
   超时限制后再取结果。

## 五、未获取

- **flag 字面值**：未解出，无。
- **可用 payload**：原文没有。
- `validateExpression` 的实现细节：原文未贴。

## 参考

- <http://c1oudfl0w0.github.io/blog/2026/04/28/CCB-3rd-%E5%86%B3%E8%B5%9B>
- 附件 `第三届"长城杯"铁人三项赛 决赛/QLwist.zip`
