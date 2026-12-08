import sys
from collections import defaultdict

def solve():
    data = sys.stdin.read().split()
    idx = 0
    N = int(data[idx]); idx+=1
    W = int(data[idx]); idx+=1
    blocks = []
    for i in range(N):
        x=int(data[idx]);idx+=1
        y=int(data[idx]);idx+=1
        blocks.append((x,y))
    Q=int(data[idx]);idx+=1
    queries=[]
    for j in range(Q):
        T=int(data[idx]);idx+=1
        A=int(data[idx]);idx+=1
        queries.append((T,A))  # A is 1-indexed

    maxT = max(t for t,a in queries)
    # 0-based block indices. posmap: (x,y)->blockidx ; occ set of (x,y)
    posmap = {}
    occ = set()
    for i,(x,y) in enumerate(blocks):
        occ.add((x,y))
        posmap[(x,y)]=i
    alive = set(range(N))

    qat = defaultdict(list)
    for j,(T,A) in enumerate(queries):
        qat[T].append(j)
    ans=[None]*Q

    for t in range(1, maxT+1):
        # 1. clear bottom row if full
        bottom = [x for x in range(1,W+1) if (x,1) in occ]
        if len(bottom)==W:
            for x in bottom:
                b=posmap[(x,1)]
                alive.discard(b)
                occ.discard((x,1))
                del posmap[(x,1)]
        # 2. fall bottom-to-top
        for (x,y) in sorted(occ):
            if y==1:
                continue
            if (x,y-1) in occ:
                continue
            b=posmap[(x,y)]
            occ.discard((x,y)); del posmap[(x,y)]
            occ.add((x,y-1)); posmap[(x,y-1)]=b
        if t in qat:
            for j in qat[t]:
                T,A=queries[j]
                ans[j] = "Yes" if (A-1) in alive else "No"

    print("\n".join(ans))

solve()