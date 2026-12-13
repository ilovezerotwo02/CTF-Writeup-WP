import hashlib
T = bytes.fromhex('a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a')
S = b'0'*64
print('sha256(target||ticket_ascii)=', hashlib.sha256(T+S).hexdigest())
print('sha256(target)=', hashlib.sha256(T).hexdigest())
