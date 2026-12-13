import base64, hashlib, hmac, json, zlib, sys

def _b64d(s):
    s += "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s)

def _b64e(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def derive_key(secret, salt="cookie-session", key_derivation="hmac", digest_method=hashlib.sha1):
    if key_derivation == "hmac":
        mac = hmac.new(secret, digestmod=digest_method)
        mac.update(salt)
        return mac.digest()
    if key_derivation == "django-concat":
        return hashlib.new(digest_method().name, salt + b"signer" + secret).digest()
    if key_derivation == "none":
        return secret
    raise ValueError(key_derivation)

def sign(payload_obj, secret, salt="cookie-session"):
    raw = json.dumps(payload_obj, separators=(",", ":"), sort_keys=False).encode()
    if zlib is not None:
        comp = zlib.compress(raw)
        if len(comp) < len(raw) - 1:
            body = b"." + _b64e(comp).encode()
        else:
            body = _b64e(raw).encode()
    payload = body
    key = derive_key(secret, salt)
    sig = hmac.new(key, payload, hashlib.sha1).digest()
    return (payload + b"." + base64.urlsafe_b64encode(sig).rstrip(b"=")).decode()

def unsign(cookie, secret, salt="cookie-session"):
    try:
        payload, sig_b64 = cookie.rsplit(".", 1)
    except ValueError:
        return None
    key = derive_key(secret, salt)
    expected = base64.urlsafe_b64encode(hmac.new(key, payload.encode(), hashlib.sha1).digest()).rstrip(b"=").decode()
    if not hmac.compare_digest(expected, sig_b64):
        return None
    return decode_payload(payload)

def decode_payload(payload):
    if payload.startswith("."):
        raw = zlib.decompress(_b64d(payload[1:]))
    else:
        raw = _b64d(payload)
    return json.loads(raw)

def peek(cookie):
    parts = cookie.split(".")
    # flask cookie: <payload>.<timestamp>.<sig>
    if len(parts) < 2:
        return None
    try:
        return decode_payload(parts[0])
    except Exception:
        return None

if __name__ == "__main__":
    c = sys.argv[1]
    print("payload:", peek(c))
