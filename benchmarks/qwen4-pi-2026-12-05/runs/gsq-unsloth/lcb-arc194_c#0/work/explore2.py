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

# Strategy: turn off (P bits + borrowed stay-1 bits) desc C, then turn on (Q bits + borrowed) asc C
def strategy_cost(A, B, C, borrow_set):
    n = len(A)
    W = sum(A[i]*C[i] for i in range(n))
    off = []  # P bits (A=1,B=0) + borrowed stay-1
    on = []   # Q bits (A=0,B=1) + borrowed stay-1
    for i in range(n):
        if A[i]==1 and B[i]==0:
            off.append(C[i])
        elif A[i]==0 and B[i]==1:
            on.append(C[i])
        elif A[i]==1 and B[i]==1 and i in borrow_set:
            off.append(C[i]); on.append(C[i])
    off.sort(reverse=True)
    on.sort()
    total = 0
    for c in off:
        W -= c; total += W
    for c in on:
        W += c; total += W
    return total

def best_over_subsets(A, B, C):
    n = len(A)
    stay1 = [i for i in range(n) if A[i]==1 and B[i]==1]
    best = float('inf')
    # enumerate subsets of stay1
    for mask in range(1 << len(stay1)):
        bs = set()
        for j in range(len(stay1)):
            if (mask >> j) & 1: bs.add(stay1[j])
        c = strategy_cost(A, B, C, bs)
        if c < best: best = c
    return best

random.seed(2)
diff = 0
for trial in range(3000):
    n = random.randint(1, 7)
    A = [random.randint(0,1) for _ in range(n)]
    B = [random.randint(0,1) for _ in range(n)]
    C = [random.randint(1, 25) for _ in range(n)]
    bf = brute(A, B, C)
    bs = best_over_subsets(A, B, C)
    if bf != bs:
        diff += 1
        if diff <= 10:
            print(f"DIFF A={A} B={B} C={C} brute={bf} subsetstrat={bs}")
print("diffs:", diff)