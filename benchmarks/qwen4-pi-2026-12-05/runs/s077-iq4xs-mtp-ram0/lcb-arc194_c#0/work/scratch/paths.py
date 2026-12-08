import heapq

def min_cost_path(A, B, C):
    N = len(A)
    start = tuple(A); target = tuple(B)
    cost_state = lambda s: sum(s[k]*C[k] for k in range(N))
    INF = float('inf')
    dist = {start: 0}
    parent = {start: None}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            # reconstruct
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
            nd = d + cost_state(ns)
            if nd < dist.get(ns, INF):
                dist[ns] = nd; parent[ns] = s
                heapq.heappush(pq, (nd, ns))
    return None

cases = [
    ([1,0,0,1,0,1],[1,0,1,1,0,0],[6,1,1,1,9,1]),
    ([0,1,0,0],[1,1,0,1],[4,4,8,5]),
    ([1,0,1,1,0,1],[1,1,1,0,1,0],[7,7,3,6,9,6]),
    ([0,1,1,1,1],[1,0,1,0,0],[7,1,8,6,9]),
    ([0,1,1,0,1,0],[0,1,1,1,0,1],[3,4,1,5,2,2]),
]
for A,B,C in cases:
    d, path = min_cost_path(A,B,C)
    print("A=",A,"B=",B,"C=",C,"cost=",d)
    print("  path:", " -> ".join("".join(map(str,p)) for p in path))
    print("  costs:", [sum(p[k]*C[k] for k in range(len(C))) for p in path])