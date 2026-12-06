import heapq, random

def brute(A, B, C):
    n = len(A)
    start = sum(A[i] << i for i in range(n))
    target = sum(B[i] << i for i in range(n))
    def weight(mask):
        w = 0
        for i in range(n):
            if (mask >> i) & 1: w += C[i]
        return w
    INF = float('inf')
    dist = [INF] * (1 << n)
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target: return d
        if d > dist[s]: continue
        for i in range(n):
            ns = s ^ (1 << i)
            nd = d + weight(ns)
            if nd < dist[ns]:
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
    return dist[target]

def strategy_cost(A, B, C, borrow_set):
    n = len(A)
    W = sum(A[i]*C[i] for i in range(n))
    off = []; on = []
    for i in range(n):
        if A[i]==1 and B[i]==0: off.append(C[i])
        elif A[i]==0 and B[i]==1: on.append(C[i])
        elif A[i]==1 and B[i]==1 and i in borrow_set:
            off.append(C[i]); on.append(C[i])
    off.sort(reverse=True); on.sort()
    total = 0
    for c in off:
        W -= c; total += W
    for c in on:
        W += c; total += W
    return total

def best_subset_info(A, B, C):
    n = len(A)
    stay1 = [i for i in range(n) if A[i]==1 and B[i]==1]
    best = float('inf'); bestmask = 0
    for mask in range(1 << len(stay1)):
        bs = {stay1[j] for j in range(len(stay1)) if (mask>>j)&1}
        c = strategy_cost(A, B, C, bs)
        if c < best: best = c; bestmask = mask
    borrowed = {stay1[j] for j in range(len(stay1)) if (bestmask>>j)&1}
    return best, borrowed, stay1

random.seed(3)
# Test threshold hypothesis: borrow iff C_j > (W0 + weightB)/(a+b+1)
mismatch = 0
examples = []
for trial in range(3000):
    n = random.randint(1, 7)
    A = [random.randint(0,1) for _ in range(n)]
    B = [random.randint(0,1) for _ in range(n)]
    C = [random.randint(1, 25) for _ in range(n)]
    bf = brute(A, B, C)
    best, borrowed, stay1 = best_subset_info(A, B, C)
    assert best == bf, (A,B,C,best,bf)
    # threshold hypothesis
    W0 = sum(A[i]*C[i] for i in range(n))
    wB = sum(B[i]*C[i] for i in range(n))
    a = sum(1 for i in range(n) if A[i]==1 and B[i]==0)
    b = sum(1 for i in range(n) if A[i]==0 and B[i]==1)
    T = (W0 + wB) / (a + b + 1)
    # check if borrowed set == {j in stay1 : C_j > T}
    hypo = {j for j in stay1 if C[j] > T}
    if hypo != borrowed:
        mismatch += 1
        if len(examples) < 8:
            examples.append((A,B,C,borrowed,hypo,T,stay1,C))
print("mismatches with threshold (W0+wB)/(a+b+1):", mismatch)
for e in examples:
    A,B,C,borrowed,hypo,T,stay1,Cc = e
    print(f"A={A} B={B} C={C} borrowed={sorted(borrowed)} hypo={sorted(hypo)} T={T:.2f} stay1C={[Cc[j] for j in stay1]}")