import hashlib
K = bytes.fromhex('67e6096a85ae67bb72f36e3c3af54fa57f520e518c68059babd9831f19cde05b')
X = bytes.fromhex('a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a')
print('SHA256(K)=', hashlib.sha256(K).hexdigest())
print('SHA256(K||X)=', hashlib.sha256(K+X).hexdigest())
print('HMAC(K,X)=', __import__('hmac').new(K, X, hashlib.sha256).hexdigest())
