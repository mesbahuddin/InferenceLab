BUF=256; MASK=BUF-1
class HW:
    """Simulated STM32 DMA circular stream + 256B buffer."""
    def __init__(s):
        s.buf=bytearray(BUF); s.ndtr=BUF
    def wr_pos(s): return BUF - s.ndtr          # hw_wr_pos()
    def feed(s, byte, isr_hook):                # one byte received by DMA
        p = BUF - s.ndtr                        # DMA writes at wr_pos
        s.buf[p]=byte & 0xFF
        s.ndtr -= 1
        if s.ndtr==BUF//2: isr_hook('HT')
        if s.ndtr==0:      isr_hook('TC'); s.ndtr=BUF   # circular reload

class Drv:
    def __init__(s,hw): s.hw=hw; s.rd_pos=0; s.rd_total=0
    def available(s):
        wr=s.hw.wr_pos(); rd=s.rd_pos
        return (wr-rd)&MASK
    def read(s, dst, max):
        hw=s.hw
        if not dst or max==0: return 0
        avail=s.available()
        if avail==0: return 0
        max=min(max,avail)
        rd=s.rd_pos&MASK; tail=BUF-rd; n1=tail if tail<max else max
        dst[0:n1]=hw.buf[rd:rd+n1]; s.rd_pos=rd+n1     # publish
        n2=max-n1
        if n2: dst[n1:n2+n1]=hw.buf[0:n2]; s.rd_pos&=MASK
        s.rd_total+=max; return max

hw=HW(); d=Drv(hw)
events=[]; seq=0; out=bytearray(); expect=bytearray()
def hook(kind): events.append(kind)
import random
random.seed(1)
# feed 3000 bytes, consume in random chunk sizes, sometimes not at all (IDLE-only bursts)
for i in range(3000):
    b=random.randrange(256); hw.feed(b,hook); expect.append(b)
    if random.random()<0.6:
        n=random.choice([1,2,3,5,17,64,128,255,300])
        tmp=bytearray(n); got=d.read(tmp,n); out+=tmp[:got]
print("HT events:",events.count('HT'),"TC events:",events.count('TC'))
print("fed:",len(expect),"read:",len(out),"match:",bytes(out)==bytes(expect))
# straddle check: force a read that starts near the end and wraps
hw2=HW(); d2=Drv(hw2); ok=True
for lap in range(3):
    for i in range(120): hw2.feed(0xA0+i%50,hook)
    tmp=bytearray(200); got=d2.read(tmp,200)
print("second scenario read len:",got)
# available() must never exceed capacity 255
hw3=HW(); d3=Drv(hw3); mx=0
for i in range(1000):
    hw3.feed(i&0xFF,hook); mx=max(mx,d3.available())
print("max available observed (capacity limit 255):",mx)

# --- corrected test: consumer keeps up (never more than 200 bytes pending) ---
def run(fed, max_pending):
    hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray()
    hook=lambda k: None
    for b in fed:
        hw.feed(b,hook); exp.append(b)
        while d.available()>0:
            tmp=bytearray(300); g=d.read(tmp,300); out+=tmp[:g]
    return bytes(out)==bytes(exp), len(out)
fed=[ (i*7+3)&0xFF for i in range(5000)]
print("drain-everything:", run(fed,None))
# bursts with idle gaps: feed up to max_pending bytes then drain
import itertools
hw=HW(); d=Drv(hw); out=bytearray(); exp=bytearray(); hook=lambda k:None
pending=0; i=0
while i<4000:
    burst=random.choice([1,2,3,10,64,128,200])
    for _ in range(burst):
        hw.feed((i*11)&0xFF,hook); exp.append(i&0xFF); i+=1
    # consume in awkward chunk sizes to force straddling reads
    while d.available()>0:
        n=random.choice([1,2,3,7,64,127,128,129,255,256])
        tmp=bytearray(n); g=d.read(tmp,n); out+=tmp[:g]
print("bursty:",bytes(out)==bytes(exp), len(out), len(exp))
