import heapq

def brute(n, A, B, C):
    # Dijkstra over states
    start = tuple(A)
    target = tuple(B)
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            return d
        if d > dist.get(s, 1 << 60):
            continue
        for i in range(n):
            t = list(s)
            t[i] ^= 1
            t = tuple(t)
            cost = sum(t[k] * C[k] for k in range(n))
            nd = d + cost
            if nd < dist.get(t, 1 << 60):
                dist[t] = nd
                heapq.heappush(pq, (nd, t))
    return -1