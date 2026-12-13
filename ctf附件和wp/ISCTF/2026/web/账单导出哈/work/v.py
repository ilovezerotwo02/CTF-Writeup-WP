import re, sys
from h import S, txt

def show(path, s, method="GET", body=None):
    st, hd, bd = s.req(method, path, body) if body is not None else s.get(path)
    t = txt(bd)
    t = re.sub(r"(?is)<style.*?</style>", "", t)
    t = re.sub(r"(?is)<script.*?</script>", "", t)
    loc = hd.get("Location")
    links = re.findall(r'(?:href|action)="([^"]+)"', t)
    forms = re.findall(r"(?is)<form.*?</form>", t)
    text = re.sub(r"(?s)<[^>]+>", "\n", t)
    text = "\n".join(l.strip() for l in text.split("\n") if l.strip())
    print("="*30, path, st, "LOC:", loc)
    print("LINKS:", sorted(set(links)))
    for f in forms:
        print("FORM:", re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", f))[:300])
    print(text[:2500])
    return st, hd, t

if __name__ == "__main__":
    s = S()
    u, p = open("cred.txt").read().split()
    s.post("/login", {"username": u, "password": p})
    for pth in sys.argv[1:]:
        show(pth, s)
