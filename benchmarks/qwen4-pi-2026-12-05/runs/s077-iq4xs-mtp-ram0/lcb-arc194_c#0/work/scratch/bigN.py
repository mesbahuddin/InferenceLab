import random
from core import cost_for_toggle

def costs(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    order=sorted(S1,key=lambda i:-C[i])
    out=[]
    for t in range(len(S1)+1):
        tg=order[:t]
        out.append(cost_for_toggle(X,Y,S1,tg,C))
    return out

random.seed(23)
maxt=0
hist={}
for trial in range(80):
    N=random.randint(30,250)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,1000) for _ in range(N)]
    cs=costs(A,B,C)
    s=len(cs)-1
    if s==0:continue
    mn=min(cs)
    argmin=cs.index(mn)
    hist[argmin]=hist.get(argmin,0)+1
    if 0<argmin<s:maxt=max(maxt,argmin)
print("max internal argmin:",maxt)
# show distribution buckets
big=sorted(hist.items(),reverse=True)[:15]
print("top argmin counts:",big)
print("max argmin seen:",max(hist))