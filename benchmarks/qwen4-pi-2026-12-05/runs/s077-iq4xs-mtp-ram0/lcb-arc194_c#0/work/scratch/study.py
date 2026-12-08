import heapq, random
from collections import Counter

def solve(A, B, C):
    N = len(A)
    start = tuple(A); target = tuple(B)
    INF = float('inf')
    dist = {start: 0}
    parent = {start: None}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            path = []
            cur = s
            while parent[cur] is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
            return d, path
        if d > dist.get(s, INF): continue
        for i in range(N):
            ns = list(s); ns[i] ^= 1; ns = tuple(ns)
            nd = d + sum(ns[k]*C[k] for k in range(N))
            if nd < dist.get(ns, INF):
                dist[ns] = nd; parent[ns] = s
                heapq.heappush(pq, (nd, ns))
    return None, None

random.seed(42)
# study flip patterns: for each coord, how many flips, and weights
for trial in range(8):
    N = random.randint(3,5)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    d, path = solve(A,B,C)
    # flip sequence
    flips = []
    prev = tuple(A)
    for st in path:
        diff = [k for k in range(N) if st[k]!=prev[k]]
        flips.append(diff[0])
        prev = st
    T = len(flips)
    # weights: op r (1-indexed) has weight T-r+1
    weights = {i: [] for i in range(N)}
    for r, i in enumerate(flips, 1):
        weights[i].append(T-r+1)
    cat = []
    for i in range(N):
        if A[i]==1 and B[i]==0: cat.append('X')
        elif A[i]==0 and B[i]==1: cat.append('Y')
        elif A[i]==1: cat.append('s1')
        else: cat.append('s0')
    print(f"A={A} B={B} C={C} cost={d} T={T}")
    print("  flips:", flips, "cat:", cat)
    print("  weights:", {i:(cat[i],C[i],weights[i]) for i in range(N) if weights[i]})