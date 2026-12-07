import random
BUF=256; MASK=BUF-1
class HW:
    def __init__(s): s.buf=bytearray(BUF); s.ndtr=BUF
    def wr_pos(s): return BUF-s.ndtr
    def feed(s,b,hook):
        s.buf[BUF-s.ndtr]=b&0xFF; s.ndtr-=1
        if s.ndtr==BUF//2: hook('HT')
        if s.ndtr==0: hook('TC'); s.ndtr=BUF
class Drv:
    def __init__(s,hw): s.hw=hw; s.rd_pos=0
    def available(s): return (s.hw.wr_pos()-s.rd_pos)&MASK
    def read(s,dst,max):          # mirrors answer.c uart_rx_read()
        hw=s.hw
        if max==0: return 0
        avail=s.available()
        if avail==0: return 0
        max=min(max,avail)
        rd=s.rd_pos&MASK; tail=BUF-rd; n1=tail if tail<max else max
        dst[0:n1]=hw.buf[rd:rd+n1]
        s.rd_pos=(rd+n1)&MASK                      # publish seg1
        n2=max-n1
        if n2:
            dst[n1:n1+n2]=hw.buf[0:n2]
            s.rd_pos=(s.rd_pos+n2)&MASK            # publish seg2
        return max
def run(fed, chunks, seed):
    random.seed(seed); hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray(); hook=lambda k:None
    for v in fed:
        hw.feed(v,hook); exp.append(v)
        for n in chunks():
            if d.available()==0: break
            tmp=bytearray(n); g=d.read(tmp,n); out+=tmp[:g]
    return bytes(out)==bytes(exp), len(out), len(exp)
full=[random.randrange(256) for _ in range(30000)]
print("drain-all  :", run(full, lambda:[300], 1))
print("one-byte   :", run(full, lambda:[1], 2))
print("awkward    :", run(full, lambda:[1,2,3,7,64,127,128,129,255,256,257], 3))
print("random     :", run(full, lambda:[random.choice([1,5,99,200,255])], 4))
