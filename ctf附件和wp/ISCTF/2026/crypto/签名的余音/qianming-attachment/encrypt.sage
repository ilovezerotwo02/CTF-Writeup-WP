from Crypto.Util.number import *
import os
from flag import *

def encrypt1():
    while True:
        p = getPrime(512)
        q = getPrime(512)
        if p != q:
            break

    if p < q:
        p, q = q, p

    n1 = p * q
    e = 65537
    m = bytes_to_long(flag1)
    c = pow(m, e, n1)

    hint1 = (p**3 - q**3) // n1
    return c,hint1, n1

def encrypt2():
    p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFFFF0000000000000000FFFFFFFF
    a = p - 3
    b = 0xB3312FA7E23EE7E4988E056BE3F82D19181D9C6EFE8141120314088F5013875AC656398D8A2ED19D2A85C8EDD3EC2AEF
    Gx = 0xAA87CA22BE8B05378EB1C71EF320AD746E1D3B628BA79B9859F741E082542A385502F25DBF55296C3A545E3872760AB7
    Gy = 0x3617DE4A96262C6F5D9E98BF9292DC29F8F41DBD289A147CE9DA3113B5F0B8C00A60B1CE1D7E819D7A431D7C90EA0E5F
    n2 = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFC7634D81F4372DDF581A0DB248B0A77AECEC196ACCC52973
    m = bytes_to_long(flag2)
    d = bytes_to_long(flag1)
    k = getPrime(30)

    F = GF(p)
    E = EllipticCurve(F, [a, b])
    G = E(Gx, Gy)
    Q = G*d
    R = G*k

    Rx,Ry = R.xy()
    r = int(Rx) % n2
    s = (inverse_mod(k,n2)*(m+d*r)) % n2
    Message = [r,s]
    return Message

c,hint1, n1 = encrypt1()
Message = encrypt2()
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output.txt'), 'w') as f:
     f.write(f"c = {c}\n")
     f.write(f"hint1 = {hint1}\n")
     f.write(f"n1 = {n1}\n ")
     f.write(f"Message = {Message}\n")

