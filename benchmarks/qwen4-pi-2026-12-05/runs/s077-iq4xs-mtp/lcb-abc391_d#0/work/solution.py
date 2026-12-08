import sys
from collections import defaultdict

def clear_times(blocks, N, W):
    # group by column, sorted Y
    cols = defaultdict(list)
    for i,(x,y) in enumerate(blocks):
        cols[x].append(y)
    for x in cols: cols[x].sort()
    counts = [len(cols.get(x,[])) for x in range(1,W+1)]
    M = min(counts)
    # t[0]=0 base; t[c] = clear time for c-th clear
    t=[0]*(M+1)
    for c in range(1,M+1):
        mx=0
        for x in range(1,W+1):
            Yc = cols[x][c-1]
            P = max(Yc-1, t[c-1])
            mx=max(mx,P)
        t[c]=mx+1
    return M, t

def solve():
    data=sys.stdin.read().split()
    idx=0
    N=int(data[idx]);idx+=1
    W=int(data[idx]);idx+=1
    blocks=[]
    for i in range(N):
        x=int(data[idx]);idx+=1;y=int(data[idx]);idx+=1
        blocks.append((x,y))
    Q=int(data[idx]);idx+=1
    queries=[]
    for j in range(Q):
        T=int(data[idx]);idx+=1;A=int(data[idx]);idx+=1
        queries.append((T,A))

    M,t=clear_times(blocks,N,W)
    # rank of each block
    cols=defaultdict(list)
    for i,(x,y) in enumerate(blocks):
        cols[x].append((y,i))
    for x in cols: cols[x].sort()
    rank=[0]*N
    for x in cols:
        for k,(y,i) in enumerate(cols[x]):
            rank[i]=k+1
    out=[]
    for (T,A) in queries:
        i=A-1; r=rank[i]
        if r>M:
            out.append("Yes")
        else:
            out.append("Yes" if T<t[r] else "No")
    print("\n".join(out))

solve()