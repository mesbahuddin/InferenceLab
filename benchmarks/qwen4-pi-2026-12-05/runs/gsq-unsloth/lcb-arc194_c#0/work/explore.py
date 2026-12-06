import heapq, random, sys
sys.setrecursionlimit(10000)

def my_formula(A, B, C):
    n = len(A)
    W = sum(A[i]*C[i] for i in range(n))
    P = []; Q = []
    for i in range(n):
        if A[i] != B[i]:
            if A[i] == 1: P.append(C[i])
            else: Q.append(C[i])
    P.sort(reverse=True); Q.sort()
    total = 0
    for c in P:
        W -= c; total += W
    for c in Q:
        W += c; total += W
    return total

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
        if s == target:
            return d
        if d > dist[s]: continue
        for i in range(n):
            ns = s ^ (1 << i)
            nd = d + weight(ns)
            if nd < dist[ns]:
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
    return dist[target]

random.seed(1)
diff_count = 0
for trial in range(2000):
    n = random.randint(1, 6)
    A = [random.randint(0,1) for _ in range(n)]
    B = [random.randint(0,1) for _ in range(n)]
    C = [random.randint(1, 20) for _ in range(n)]
    bf = brute(A, B, C)
    mf = my_formula(A, B, C)
    if bf != mf:
        diff_count += 1
        if diff_count <= 10:
            print(f"DIFF A={A} B={B} C={C} brute={bf} formula={mf}")
print("total diffs:", diff_count)