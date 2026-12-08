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

def cost_for_toggle(X, Y, S1, toggle, C, asc_order='largest_last'):
    p, q = len(X), len(Y)
    t = len(toggle)
    T = p + q + 2*t
    R = p + t
    cost = 0
    # descending phase: X and toggle s1-offs, sorted by C desc, positions 1..R
    desc = [(C[i],'X') for i in X] + [(C[i],'off') for i in toggle]
    desc.sort(key=lambda x:-x[0])
    for idx,(c,typ) in enumerate(desc):
        r = idx+1
        if typ=='X': cost += c*(r-1)
        else: cost += c*r
    # ascending phase: Y and toggle s1-ons, positions R+1..T
    asc = [(C[i],'Y') for i in Y] + [(C[i],'on') for i in toggle]
    if asc_order=='largest_last':
        asc.sort(key=lambda x:x[0])
    else:
        asc.sort(key=lambda x:-x[0])
    for idx,(c,typ) in enumerate(asc):
        r = R+idx+1
        if typ=='Y': cost += c*(T-r+1)
        else: cost += c*(T-r)
    # untoggled s1
    for i in S1:
        if i not in toggle: cost += C[i]*T
    return cost

def solve_candidate(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    best=None
    S1sorted=sorted(S1,key=lambda i:-C[i])
    for t in range(len(S1)+1):
        toggle=set(S1sorted[:t])
        c=cost_for_toggle(X,Y,S1,toggle,C)
        if best is None or c<best: best=c
    return best

random.seed(5)
mis=0
for trial in range(300):
    N=random.randint(2,7)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,9) for _ in range(N)]
    opt=solve_dijkstra(A,B,C)
    cand=solve_candidate(A,B,C)
    if cand!=opt:
        mis+=1
        if mis<=8: print("MISMATCH",A,B,C,"opt",opt,"cand",cand)
print("mismatches:",mis,"/300")