import heapq, random
from core import solve_dijkstra

def analyze(A,B,C):
    N=len(A)
    # dijkstra path
    start=tuple(A);target=tuple(B)
    dist={start:0};par={start:None};pq=[(0,start)]
    while pq:
        d,s=heapq.heappop(pq)
        if s==target:break
        if d>dist.get(s,1e18):continue
        for i in range(N):
            ns=list(s);ns[i]^=1;ns=tuple(ns)
            nd=d+sum(ns[k]*C[k] for k in range(N))
            if nd<dist.get(ns,1e18):dist[ns]=nd;par[ns]=s;heapq.heappush(pq,(nd,ns))
    path=[];cur=target
    while par[cur] is not None:path.append(cur);cur=par[cur]
    path.reverse()
    flips=[];prev=tuple(A)
    for st in path:
        for i in range(N):
            if st[i]!=prev[i]:flips.append(i);break
        prev=st
    # detect s1 toggling: an s1 coord flipped off then on
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    toggled=set()
    cnt={i:0 for i in S1}
    for i in flips:
        if i in cnt: cnt[i]+=1
    for i in S1:
        if cnt[i]==2: toggled.add(i)
    return len(path), sorted([C[i] for i in toggled],reverse=True), flips, S1

random.seed(3)
found=0
for _ in range(4000):
    if found>=8:break
    N=random.randint(4,7)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,15) for _ in range(N)]
    T,toggled,flips,S1=analyze(A,B,C)
    if toggled:
        found+=1
        X=[i for i in range(N) if A[i]==1 and B[i]==0]
        Y=[i for i in range(N) if A[i]==0 and B[i]==1]
        kind={i:('X' if i in X else 'Y' if i in Y else 's1' if A[i]==1 else 's0') for i in range(N)}
        print(f"A={A} B={B} C={C}")
        print(f"  X(C)={sorted([C[i] for i in X],reverse=True)} Y(C)={sorted([C[i] for i in Y],reverse=True)} s1(C)={sorted([C[i] for i in S1],reverse=True)}")
        print(f"  opt T={T} toggled_C={toggled}")
        print(f"  flips:",[(r+1,kind[i],C[i]) for r,i in enumerate(flips)])
        print()