import heapq, random
from itertools import combinations

def solve_dijkstra(A, B, C):
    N = len(A)
    start = tuple(A); target = tuple(B)
    INF = float('inf')
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target: return d
        if d > dist.get(s, INF): continue
        for i in range(N):
            ns = list(s); ns[i] ^= 1; ns = tuple(ns)
            nd = d + sum(ns[k]*C[k] for k in range(N))
            if nd < dist.get(ns, INF):
                dist[ns]=nd; heapq.heappush(pq,(nd,ns))
    return None

def cost_of_strategy(A, B, C, toggle_set):
    # hypothesized structure:
    # positions: s1-offs (toggle_set sorted by C desc) at top,
    # then X (desc C), then bottom = Y (desc C) and s1-ons (desc C) assigned
    # to bottom positions to minimize sum via greedy/assignment.
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    t=len(toggle_set)
    T=len(X)+len(Y)+2*t
    # top: s1-offs (toggle_set desc C) positions 1..t, X desc C positions t+1..t+p
    # Actually need to decide top ordering between s1-off and X too.
    # For now: s1-offs first (desc C), then X (desc C).
    s1off=sorted(toggle_set, key=lambda i:-C[i])
    Xs=sorted(X, key=lambda i:-C[i])
    # bottom: Y (desc C) and s1-ons (toggle_set desc C) -> assign to positions t+p+1..T
    # cost: Y at pos r -> C*(T-r+1); s1-on at pos b -> C*(T-b)  [off-cost C*a handled separately]
    # off-cost for s1 k at position a: C_k * a
    total=0
    pos=1
    for k in s1off:
        total += C[k]*pos  # off-cost
        pos+=1
    for i in Xs:
        total += C[i]*(pos-1)
        pos+=1
    # bottom positions pos..T
    # items: Y's (cost C*(T-r+1) at pos r), s1-ons (cost C*(T-r) at pos r)
    items=[]
    for j in Y: items.append((C[j],'Y'))
    for k in toggle_set: items.append((C[k],'on'))
    # assign to positions pos..T (there are len(items) of them)
    positions=list(range(pos,T+1))
    # brute force assignment if small
    best=None
    if len(items)<=8:
        for perm in __import__('itertools').permutations(range(len(items))):
            s=0
            for idx,p in enumerate(perm):
                r=positions[p]
                c,typ=items[idx]
                if typ=='Y': s+=c*(T-r+1)
                else: s+=c*(T-r)
            if best is None or s<best: best=s
    else:
        # greedy: sort by C desc, assign... approximate
        items.sort(key=lambda x:-x[0])
        s=0
        for idx,(c,typ) in enumerate(items):
            r=positions[idx]
            if typ=='Y': s+=c*(T-r+1)
            else: s+=c*(T-r)
        best=s
    total+=best
    # untoggled s1
    for i in S1:
        if i not in toggle_set: total+=C[i]*T
    return total

random.seed(11)
mismatch=0
for trial in range(200):
    N=random.randint(2,6)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,9) for _ in range(N)]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    if len(S1)>6: continue
    opt=solve_dijkstra(A,B,C)
    # try all toggle subsets, take min of strategy
    best=None
    for r in range(len(S1)+1):
        for combo in combinations(S1,r):
            cs=cost_of_strategy(A,B,C,set(combo))
            if best is None or cs<best: best=cs
    if best!=opt:
        mismatch+=1
        if mismatch<=5:
            print("MISMATCH",A,B,C,"opt",opt,"strategy",best)
print("mismatches:",mismatch)