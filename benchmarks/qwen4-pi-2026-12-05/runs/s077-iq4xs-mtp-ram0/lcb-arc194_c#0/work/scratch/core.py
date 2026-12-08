import heapq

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
    desc = [(C[i],'X') for i in X] + [(C[i],'off') for i in toggle]
    desc.sort(key=lambda x:-x[0])
    for idx,(c,typ) in enumerate(desc):
        r = idx+1
        if typ=='X': cost += c*(r-1)
        else: cost += c*r
    asc = [(C[i],'Y') for i in Y] + [(C[i],'on') for i in toggle]
    if asc_order=='largest_last':
        asc.sort(key=lambda x:x[0])
    else:
        asc.sort(key=lambda x:-x[0])
    for idx,(c,typ) in enumerate(asc):
        r = R+idx+1
        if typ=='Y': cost += c*(T-r+1)
        else: cost += c*(T-r)
    for i in S1:
        if i not in toggle: cost += C[i]*T
    return cost