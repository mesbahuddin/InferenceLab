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

random.seed(13)
concave=0;convex=0;neither=0
min_at_0=0;min_at_s=0;min_internal=0;total=0
diff_patterns={}
for _ in range(600):
    N=random.randint(2,8)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,12) for _ in range(N)]
    cs=costs(A,B,C)
    if len(cs)<3:continue
    total+=1
    diffs=[cs[i+1]-cs[i] for i in range(len(cs)-1)]
    is_concave=all(diffs[i]>=diffs[i+1] for i in range(len(diffs)-1))
    is_convex=all(diffs[i]<=diffs[i+1] for i in range(len(diffs)-1))
    if is_concave:concave+=1
    elif is_convex:convex+=1
    else:neither+=1
    mn=min(cs);argmin=cs.index(mn)
    if argmin==0:min_at_0+=1
    elif argmin==len(cs)-1:min_at_s+=1
    else:min_internal+=1
print("total",total)
print("concave",concave,"convex",convex,"neither",neither)
print("min at t=0:",min_at_0," at t=s:",min_at_s," internal:",min_internal)