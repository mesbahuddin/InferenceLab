import random
from core import cost_for_toggle, solve_dijkstra

class BIT:
    __slots__=('m','cnt','sm','tot')
    def __init__(self,m):
        self.m=m; self.cnt=[0]*(m+1); self.sm=[0]*(m+1); self.tot=0
    def add(self,i,v):
        self.tot+=1
        while i<=self.m:
            self.cnt[i]+=1; self.sm[i]+=v; i+=i&-i
    def qcnt(self,i):
        r=0
        while i>0:
            r+=self.cnt[i]; i-=i&-i
        return r
    def qsum(self,i):
        r=0
        while i>0:
            r+=self.sm[i]; i-=i&-i
        return r

def solve_fast(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    p,q,s=len(X),len(Y),len(S1)
    Xsum=sum(C[i] for i in X)
    S1sum=sum(C[i] for i in S1)
    order=sorted(S1,key=lambda i:-C[i])
    vals=sorted(set([C[i] for i in X+Y+S1]))
    m=len(vals)
    idx={v:k+1 for k,v in enumerate(vals)}
    db=BIT(m); ab=BIT(m)
    # init desc merge with X, asc merge with Y
    for i in X: db.add(idx[C[i]],C[i])
    for i in Y: ab.add(idx[C[i]],C[i])
    Sd=sum(c*(k+1) for k,c in enumerate(sorted([C[i] for i in X],reverse=True)))
    Sa=sum(c*(k+1) for k,c in enumerate(sorted([C[i] for i in Y],reverse=True)))
    Zsum=0; T=p+q
    best=(Sd-Xsum)+(Sa-0)+T*(S1sum-0)
    for t in range(1,s+1):
        z=C[order[t-1]]; zi=idx[z]
        # desc
        G=db.tot-db.qcnt(zi); E=db.qcnt(zi)-db.qcnt(zi-1); Sl=db.qsum(zi-1)
        Sd += z*(G+E+1)+Sl
        db.add(zi,z)
        # asc
        G=ab.tot-ab.qcnt(zi); E=ab.qcnt(zi)-ab.qcnt(zi-1); Sl=ab.qsum(zi-1)
        Sa += z*(G+E+1)+Sl
        ab.add(zi,z)
        Zsum+=z; T+=2
        tot=(Sd-Xsum)+(Sa-Zsum)+T*(S1sum-Zsum)
        if tot<best: best=tot
    return best

random.seed(202)
mism=0
for trial in range(400):
    N=random.randint(2,9)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,12) for _ in range(N)]
    a=solve_dijkstra(A,B,C)
    b=solve_fast(A,B,C)
    if a!=b:
        mism+=1
        if mism<6: print("MISMATCH dijkstra",a,b,A,B,C)
print("fast vs dijkstra mismatches:",mism,"/400")