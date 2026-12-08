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
    Xs = sorted((C[i] for i in X), reverse=True)
    Ys = sorted((C[i] for i in Y), reverse=True)
    total = m*S_ND
    for mult,c in enumerate(Xs): total += c*mult
    for mult,c in enumerate(Ys,1): total += c*mult
    return total

random.seed(7)
shown=0
for trial in range(3000):
    N = random.randint(2,6)
    A = [random.randint(0,1) for _ in range(N)]
    B = [random.randint(0,1) for _ in range(N)]
    C = [random.randint(1,9) for _ in range(N)]
    if not any(A[i]==1 and B[i]==1 for i in range(N)): continue
    bf,path = solve(A,B,C); fm = formula_single(A,B,C)
    if bf == fm: continue
    # extract flips
    flips=[]; prev=tuple(A)
    for st in path:
        flips.append([k for k in range(N) if st[k]!=prev[k]][0]); prev=st
    T=len(flips)
    cat=['X' if (A[i]==1 and B[i]==0) else 'Y' if (A[i]==0 and B[i]==1) else 's1' if A[i]==1 else 's0' for i in range(N)]
    weights={i:[] for i in range(N)}
    for r,i in enumerate(flips,1): weights[i].append(T-r+1)
    print(f"A={A} B={B} C={C} bf={bf} fm={fm} T={T}")
    print("  cat:",cat)
    print("  flips:",flips)
    print("  toggled s1:", {i:(C[i],weights[i]) for i in range(N) if cat[i]=='s1' and len(weights[i])>1})
    shown+=1
    if shown>=6: break