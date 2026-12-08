import heapq, random
from core import solve_dijkstra

def trace(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    print(f"A={A} B={B} C={C}")
    print(f"X(C)={sorted([C[i] for i in X],reverse=True)} Y(C)={sorted([C[i] for i in Y],reverse=True)} s1(C)={sorted([C[i] for i in S1],reverse=True)}")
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
    T=len(path)
    kind=['X' if A[i]==1 and B[i]==0 else 'Y' if A[i]==0 and B[i]==1 else 's1' if A[i]==1 else 's0' for i in range(N)]
    print("opt",T,"flips:",[(r+1,kind[i],C[i]) for r,i in enumerate(flips)])
    m=[0]*N
    for st in path:
        for i in range(N):
            if st[i]:m[i]+=1
    print("mults:",[(kind[i],C[i],m[i]) for i in range(N)])

random.seed(2)
for _ in range(6):
    N=random.randint(5,8)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,15) for _ in range(N)]
    trace(A,B,C);print()