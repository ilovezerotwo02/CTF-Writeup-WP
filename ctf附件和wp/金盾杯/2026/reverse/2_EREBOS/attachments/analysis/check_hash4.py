import hashlib
X = bytes.fromhex('a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a')
Y = bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
# Common key sizes: zero prefix, ASCII hex prefix, little/big length prefix
cands = [b'', bytes(32), bytes(64), X.hex().encode(), X[::-1], b'LOOM/enc/v1', b'LOOM/mac/v1']
for p in cands:
    for q in [b'', X, X.hex().encode()]:
        for data in [p+q, q+p]:
            if hashlib.sha256(data).hexdigest().startswith(('a055da','a46400')):
                print('MATCH', data.hex())
print('done')
