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

random.seed(13)
internal=[]
for _ in range(2000):
    N=random.randint(2,8)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,12) for _ in range(N)]
    cs=costs(A,B,C)
    if len(cs)<4:continue
    mn=min(cs);argmin=cs.index(mn)
    if 0<argmin<len(cs)-1:
        # check it's a strict interior min (lower than both endpoints)
        internal.append((A,B,C,cs,argmin))
print("internal min cases:",len(internal))
for A,B,C,cs,argmin in internal[:10]:
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    print(f"A={A} B={B} C={C}")
    print(f"  X(C)={sorted([C[i] for i in X],reverse=True)} Y(C)={sorted([C[i] for i in Y],reverse=True)} s1(C)={sorted([C[i] for i in S1],reverse=True)}")
    print(f"  costs={cs} argmin={argmin}")