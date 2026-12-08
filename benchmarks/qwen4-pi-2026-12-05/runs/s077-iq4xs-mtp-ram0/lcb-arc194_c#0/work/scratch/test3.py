import heapq, random

def solve(A, B, C):
    N = len(A)
    start = tuple(A); target = tuple(B)
    INF = float('inf')
    dist = {start: 0}; parent = {start: None}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            path=[]; cur=s
            while parent[cur] is not None: path.append(cur); cur=parent[cur]
            path.reverse(); return d, path
        if d > dist.get(s, INF): continue
        for i in range(N):
            ns = list(s); ns[i] ^= 1; ns = tuple(ns)
            nd = d + sum(ns[k]*C[k] for k in range(N))
            if nd < dist.get(ns, INF):
                dist[ns]=nd; parent[ns]=s; heapq.heappush(pq,(nd,ns))
    return None, None

def formula_single(A, B, C):
    N = len(A)
    X = [i for i in range(N) if A[i]==1 and B[i]==0]
    Y = [i for i in range(N) if A[i]==0 and B[i]==1]
    m = len(X)+len(Y)
    S_ND = sum(C[i] for i in range(N) if A[i]==B[i]==1)
    Xs = sorted((C[i] for i in X), reverse=True)   # multipliers 0,1,2,...
    Ys = sorted((C[i] for i in Y), reverse=True)   # multipliers 1,2,3,...
    total = m*S_ND
    for mult,c in enumerate(Xs): total += c*mult
    for mult,c in enumerate(Ys,1): total += c*mult
    return total

random.seed(7)
bad=0
for trial in range(500):
    N = random.randint(1,6)
    while True:
        A = [random.randint(0,1) for _ in range(N)]
        B = [random.randint(0,1) for _ in range(N)]
        if not any(A[i]==1 and B[i]==1 for i in range(N)): break
    C = [random.randint(1,9) for _ in range(N)]
    bf,_ = solve(A,B,C); fm = formula_single(A,B,C)
    if bf != fm:
        bad+=1
        if bad<=3: print("MISMATCH(no s1):",A,B,C,bf,fm)
print("bad no-s1:", bad, "/500")

# with same1: how often does formula fail, and by how much?
gaps=[]
for trial in range(500):
    N = random.randint(2,6)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    bf,_ = solve(A,B,C); fm = formula_single(A,B,C)
    if bf != fm: gaps.append(fm-bf)
print("with-s1 mismatches:", len(gaps), "gap range:", (min(gaps),max(gaps)) if gaps else None)