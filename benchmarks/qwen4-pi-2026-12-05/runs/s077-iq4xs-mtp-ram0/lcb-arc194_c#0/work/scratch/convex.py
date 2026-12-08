import random
from core import solve_dijkstra, cost_for_toggle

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

random.seed(11)
convex=0;nonconvex=0;unimodal=0;multi_local=0
examples=[]
for _ in range(400):
    N=random.randint(2,7)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,12) for _ in range(N)]
    cs=costs(A,B,C)
    if len(cs)<3:continue
    diffs=[cs[i+1]-cs[i] for i in range(len(cs)-1)]
    # convex if diffs non-decreasing
    is_convex=all(diffs[i]<=diffs[i+1] for i in range(len(diffs)-1))
    # count local minima (strict)
    loc=[]
    for i in range(len(cs)):
        left=cs[i-1] if i>0 else 1e18
        right=cs[i+1] if i<len(cs)-1 else 1e18
        if cs[i]<=left and cs[i]<=right:loc.append(i)
    if is_convex:convex+=1
    else:
        nonconvex+=1
        if len(examples)<5:examples.append((A,B,C,cs,diffs))
    if len(loc)>1:multi_local+=1
print("convex",convex,"nonconvex",nonconvex,"multi_local_min",multi_local)
for A,B,C,cs,diffs in examples:
    print("A",A,"B",B,"C",C)
    print("  costs",cs,"diffs",diffs)