import heapq

def brute_path(n, A, B, C):
    start = tuple(A)
    target = tuple(B)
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
                prev, flip = parent[cur]
                path.append(flip)
                cur = prev
            path.reverse()
            return d, path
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
                parent[t] = (s, i + 1)
                heapq.heappush(pq, (nd, t))
    return -1, None

n = 8
A = [0, 1, 1, 0, 1, 1, 0, 0]
B = [1, 0, 0, 0, 0, 1, 0, 1]
C = [1, 9, 4, 8, 8, 9, 4, 6]
d, path = brute_path(n, A, B, C)
print("cost:", d, "flips:", path)
cur = list(A)
for f in path:
    cur[f-1] ^= 1
    print("flip", f, "A=", cur, "cost paid =", sum(cur[k]*C[k] for k in range(n)))