import heapq, random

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
            path = []; cur = s
            while parent[cur] is not None:
                path.append(cur); cur = parent[cur]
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

def formula_single(A, B, C):
    N = len(A)
    X = [i for i in range(N) if A[i]==1 and B[i]==0]
    Y = [i for i in range(N) if A[i]==0 and B[i]==1]
    m = len(X)+len(Y)
    S_ND = sum(C[i] for i in range(N) if A[i]==B[i]==1)
    Xs = sorted((C[i] for i in X), reverse=True)
    Ys = sorted((C[i] for i in Y))
    total = m*S_ND
    t = 1
    for c in Xs: total += c*(t-1); t += 1
    t = m
    for c in Ys: total += c*(m - t + 1); t -= 1
    return total

random.seed(7)
# Test 1: no same1 coords (A_i=B_i=1 never), compare with single-flip formula
bad=0
for trial in range(400):
    N = random.randint(1,6)
    while True:
        A = [random.randint(0,1) for _ in range(N)]
        B = [random.randint(0,1) for _ in range(N)]
        if not any(A[i]==1 and B[i]==1 for i in range(N)):
            break
    C = [random.randint(1,9) for _ in range(N)]
    bf,_ = solve(A,B,C); fm = formula_single(A,B,C)
    if bf != fm:
        bad+=1
        if bad<=3: print("MISMATCH(no s1):",A,B,C,bf,fm)
print("bad no-s1:", bad)

# Test 2: with same1 coords
bad=0
for trial in range(400):
    N = random.randint(2,6)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    bf,_ = solve(A,B,C); fm = formula_single(A,B,C)
    if bf != fm:
        bad+=1
print("bad with-s1 (formula wrong count):", bad, "/400")