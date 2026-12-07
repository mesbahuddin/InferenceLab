import random, io, re
base=open(r"%USERPROFILE%\AppData\Local\Temp\rxtest\sim.py",encoding='utf-8').read()
head=base.split("hw=HW(); d=Drv(hw)")[0]
ns={}
exec(head, ns)
HW,Drv=ns['HW'],ns['Drv']
random.seed(7); hook=lambda k:None
hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray()
for i in range(4000):
    burst=random.choice([1,2,3,10,64,128,200])
    for _ in range(burst):
        v=random.randrange(256); hw.feed(v,hook); exp.append(v)
    while d.available()>0:
        n=random.choice([1,2,3,7,64,127,128,129,255,256])
        tmp=bytearray(n); g=d.read(tmp,n); out+=tmp[:g]
print("bursty match:", bytes(out)==bytes(exp), len(out), len(exp))

# strict capacity test: drain whenever >=255 pending
hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray()
for i in range(20000):
    v=random.randrange(256); hw.feed(v,hook); exp.append(v)
    if d.available()>=255:
        tmp=bytearray(255); g=d.read(tmp,255); out+=tmp[:g]
print("at-capacity match:", bytes(out)==bytes(exp), len(out))

# single-byte-at-a-time consumer across many wraps
hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray()
for i in range(20000):
    v=(i*13+1)&0xFF; hw.feed(v,hook); exp.append(v)
    tmp=bytearray(1); g=d.read(tmp,1); out+=tmp[:g]
print("byte-at-a-time match:", bytes(out)==bytes(exp), len(out))
