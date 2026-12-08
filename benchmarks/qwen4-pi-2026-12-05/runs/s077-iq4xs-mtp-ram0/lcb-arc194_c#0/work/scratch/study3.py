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

random.seed(3)
# For instances, compute optimal multipliers m_i = #states(s_1..s_T) with coord i =1
for trial in range(6):
    N = random.randint(4,5)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    d, path = solve(A,B,C)
    if path is None: continue
    T = len(path)
    m = [0]*N
    for st in path:
        for i in range(N):
            if st[i]: m[i]+=1
    cat=['X' if (A[i]==1 and B[i]==0) else 'Y' if (A[i]==0 and B[i]==1) else 's1' if A[i]==1 else 's0' for i in range(N)]
    print(f"A={A} B={B} C={C} opt={d} T={T}")
    print("  (cat, C, mult):", [(cat[i],C[i],m[i]) for i in range(N)])