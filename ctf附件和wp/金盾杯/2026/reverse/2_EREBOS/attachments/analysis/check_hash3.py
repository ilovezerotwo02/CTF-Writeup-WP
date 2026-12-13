import hashlib
K = bytes.fromhex('67e6096a85ae67bb72f36e3c3af54fa57f520e518c68059babd9831f19cde05b')
X = bytes.fromhex('a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a')
for n in range(65):
    h = hashlib.sha256(bytes([n]) + X).digest()
    if h.hex().startswith(('a055da','a46400')):
        print(n, h.hex())
print('candidates done')
