import sys
import heapq

def solve(A, B, C):
    # Exact brute force: Dijkstra over all 2^N states of A (bitmask).
    # From state u, flipping bit i costs sum of C_k over set bits of u^(1<<i).
    n = len(A)
    start = 0
    target = 0
    for i in range(n):
        if A[i] == 1:
            start |= 1 << i
        if B[i] == 1:
            target |= 1 << i
    size = 1 << n
    cost = [0] * size
    for mask in range(1, size):
        lb = mask & -mask
        cost[mask] = cost[mask ^ lb] + C[lb.bit_length() - 1]
    INF = float('inf')
    dist = [INF] * size
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        if u == target:
            return d
        for i in range(n):
            v = u ^ (1 << i)
            nd = d + cost[v]
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist[target]

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = [1 if t == b'1' else 0 for t in data[1:1 + n]]
    B = [1 if t == b'1' else 0 for t in data[1 + n:1 + 2 * n]]
    C = [int(t) for t in data[1 + 2 * n:1 + 3 * n]]
    print(solve(A, B, C))

if __name__ == "__main__":
    main()