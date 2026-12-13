import pickle, re
kept=pickle.load(open('/home/zerotwo/isctf4/vs/_conns.pkl','rb'))
for key,cbuf,sbuf in kept:
    if not re.match(rb'^\x00?(GET|POST) ', cbuf):
        print("="*60)
        print("KEY", key)
        print("C2S", len(cbuf), cbuf[:400])
        print("S2C", len(sbuf), sbuf[:400])
