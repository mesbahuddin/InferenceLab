import heapq, sys
from itertools import product

def min_cost(A, B, C):
    N = len(A)
    start = tuple(A)
    target = tuple(B)
    # Dijkstra over 2^N states, edge cost = cost(destination state)
    cost_state = lambda s: sum(s[k]*C[k] for k in range(N))
    INF = float('inf')
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            return d
        if d > dist.get(s, INF):
            continue
        for i in range(N):
            ns = list(s)
            ns[i] ^= 1
            ns = tuple(ns)
            nd = d + cost_state(ns)
            if nd < dist.get(ns, INF):
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
    return dist.get(target, INF)

def formula(A, B, C):
    N = len(A)
    X = [i for i in range(N) if A[i]==1 and B[i]==0]
    Y = [i for i in range(N) if A[i]==0 and B[i]==1]
    m = len(X)+len(Y)
    S_ND = sum(C[i] for i in range(N) if A[i]==B[i]==1)
    Xs = sorted((C[i] for i in X), reverse=True)
    Ys = sorted((C[i] for i in Y))  # ascending; largest C gets largest t
    total = m*S_ND
    t = 1
    for c in Xs:
        total += c*(t-1)
        t += 1
    t = m
    for c in Ys:
        total += c*(m - t + 1)
        t -= 1
    return total

import random
random.seed(1)
bad = 0
for trial in range(300):
    N = random.randint(1,6)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    bf = min_cost(A,B,C)
    fm = formula(A,B,C)
    if bf != fm:
        bad += 1
        if bad <= 5:
            print("MISMATCH", A, B, C, "brute:", bf, "formula:", fm)
print("bad:", bad)