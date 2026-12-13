import base64, struct

M = 0xffffffff
DELTA = 0x9e3779b9

first = base64.b64decode('QzBOR3JAZHVJYXQxb240X3VfRjFuZF8=').decode()
iv = b'QzBOR3JAZHVJYXQx'   # first 16 bytes of the base64 string of `first`
key = list(struct.unpack('<4I', first[:16].encode()))
target = base64.b64decode('g6rwR13VlbI84/yzhAr/0VQSlcoMSupR9rgYMr5zMtY=')
print('first fragment =', first)
print('iv =', iv)
print('key =', [hex(x) for x in key])
print('ciphertext len =', len(target), target.hex())

def enc_block(v, rounds=19):
    v = list(v)
    for r in range(1, rounds+1):
        s = (r * DELTA) & M
        e = (s >> 2) & 3
        for i in range(4):
            y = v[(i+1)&3]
            z = v[(i-1)&3]
            mx = (((z >> 5) ^ ((y << 2) & M)) + (((y >> 3) ^ ((z << 4) & M)) & M)) & M
            v[i] = (v[i] + (mx ^ (((s ^ y) + (key[(e ^ i) & 3] ^ z)) & M))) & M
    return v

def dec_block(v, rounds=19):
    v = list(v)
    for r in range(rounds, 0, -1):
        s = (r * DELTA) & M
        e = (s >> 2) & 3
        for i in range(3, -1, -1):
            y = v[(i+1)&3]
            z = v[(i-1)&3]
            mx = (((z >> 5) ^ ((y << 2) & M)) + (((y >> 3) ^ ((z << 4) & M)) & M)) & M
            v[i] = (v[i] - (mx ^ (((s ^ y) + (key[(e ^ i) & 3] ^ z)) & M))) & M
    return v

# sanity: enc/dec round-trip
t = [0x11223344, 0x55667788, 0x99aabbcc, 0xddeeff00]
assert dec_block(enc_block(t)) == t, 'XXTEA inverse mismatch'

plain = b''
for off in range(0, len(target), 16):
    block = target[off:off+16]
    # CBC-like whitening: first block uses the base64 string of fragment 1,
    # later blocks use the previous ciphertext block (rbx = out + i)
    cur_iv = iv if off == 0 else target[off-16:off]
    v = list(struct.unpack('<4I', block))
    v0 = dec_block(v)
    raw = struct.pack('<4I', *v0)
    plain += bytes(a ^ b for a,b in zip(raw, cur_iv))
print('decrypted padded plaintext =', plain)
flag = 'ISCTF{' + first + plain[:24].decode('latin1') + '}'
print('FLAG =', flag, 'len =', len(flag))
