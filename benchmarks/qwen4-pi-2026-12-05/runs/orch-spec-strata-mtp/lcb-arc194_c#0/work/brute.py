import sys, heapq

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    B = data[1+n:1+2*n]
    C = [int(x) for x in data[1+2*n:1+3*n]]
    start = 0
    target = 0
    for i in range(n):
        if A[i] == b'1':
            start |= 1 << i
        if B[i] == b'1':
            target |= 1 << i
    # weight of each mask
    w = [0] * (1 << n)
    for mask in range(1, 1 << n):
        lb = mask & -mask
        i = lb.bit_length() - 1
        w[mask] = w[mask ^ lb] + C[i]
    # Dijkstra from start to target; edge cost = weight of new mask
    INF = float('inf')
    dist = [INF] * (1 << n)
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == target:
            print(d)
            return
        if d > dist[u]:
            continue
        for i in range(n):
            v = u ^ (1 << i)
            nd = d + w[v]
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    print(-1)  # unreachable (shouldn't happen)

main()