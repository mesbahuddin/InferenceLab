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

random.seed(17)
argmin_dist={}
max_internal=0
for _ in range(5000):
    N=random.randint(2,9)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,12) for _ in range(N)]
    cs=costs(A,B,C)
    if len(cs)<3:continue
    mn=min(cs)
    # all argmins (in case of ties take the smallest t)
    for i,c in enumerate(cs):
        if c==mn:
            argmin_dist[i]=argmin_dist.get(i,0)+1
            break
    for i,c in enumerate(cs):
        if 0<i<len(cs)-1 and c==mn:
            max_internal=max(max_internal,i)
print("argmin distribution (t: count):",dict(sorted(argmin_dist.items())))
print("max internal argmin:",max_internal)