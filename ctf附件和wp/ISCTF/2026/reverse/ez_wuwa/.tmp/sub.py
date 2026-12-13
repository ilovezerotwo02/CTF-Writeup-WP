import sys, json, ssl, urllib.request
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'https://isctf2026.bluesharkinfo.com/api/v1'
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

TOKEN = None


def req(method, path, body=None, token=None, raw=False):
    url = BASE + path
    data = None
    hdr = {'Accept': 'application/json', 'User-Agent': 'Mozilla/5.0'}
    if body is not None:
        data = json.dumps(body).encode()
        hdr['Content-Type'] = 'application/json'
    if token:
        hdr['Authorization'] = 'Bearer ' + token
    r = urllib.request.Request(url, data=data, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(r, context=CTX, timeout=30) as f:
            b = f.read()
            return f.status, (b if raw else json.loads(b.decode() or 'null'))
    except urllib.error.HTTPError as e:
        b = e.read()
        try:
            return e.code, json.loads(b.decode() or 'null')
        except Exception:
            return e.code, b[:400]
    except Exception as e:
        return -1, str(e)


def login():
    global TOKEN
    s, d = req('POST', '/login', {'username': 'ilovezerotwo', 'password': '1951512663'})
    print('login', s)
    TOKEN = d['data']['token'] if isinstance(d, dict) and 'data' in d else None
    return TOKEN


if __name__ == '__main__':
    login()
    s, d = req('GET', '/challenges/127', token=TOKEN)
    print('challenge', s)
    if isinstance(d, dict):
        c = d.get('data', d)
        for k in ('id', 'title', 'solved', 'solves', 'score', 'category'):
            print(' ', k, '=', c.get(k))

    cands = [
        'ISCTF{d6f8e5ffc687c1c2957f676034c4324b76d235f48cb2bfa31edc1c896c563212}',
        'ISCTF{29da926248aee1fc4945f9a0896b5366c4c224c4429f96d79dcd738d2c1f7f27}',
        'ISCTF{036716ef20d3aec73fce75ea13af8af2dbc7671bb546ac02ebcc3e915e58f4fc}',
    ]
    for f in cands:
        s, d = req('POST', '/challenge/submit', {'challenge_id': 127, 'flag': f}, token=TOKEN)
        print('submit', s, json.dumps(d, ensure_ascii=False)[:300])
        print('   ', f)
