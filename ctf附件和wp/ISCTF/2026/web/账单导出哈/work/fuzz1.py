from h import S, txt
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
cands = """api/check api/safe api/safecheck api/security api/security_check api/check_url api/url_check api/ssrf
api/orders api/order api/orders/1 api/admin api/users api/user api/me api/profile api/sync api/mirror
api/status api/debug api/flag api/health api/ping api/export/check api/export_check api/verify api/fetch
api/preview api/proxy api/recommend api/export api/login api/register check safe ssrf health
api/v1/check api/v1/export api/config api/info api/metrics api/robots.txt robots.txt""".split()
for c in cands:
    p2 = "/"+c
    st,hd,bd=s.get(p2)
    if st!=404:
        print(st, p2, len(bd), txt(bd)[:200].replace("\n"," "))
