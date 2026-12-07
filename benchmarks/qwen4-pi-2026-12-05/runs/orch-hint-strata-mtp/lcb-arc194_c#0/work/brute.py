import sys
import heapq

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    A = tuple(int(next(it)) for _ in range(n))
    B = tuple(int(next(it)) for _ in range(n))
    C = [int(next(it)) for _ in range(n)]

    if n > 20:
        # Brute force is only intended for small N.
        print("N too large for brute force", file=sys.stderr)
        return

    start = A
    target = B
    dist = {start: 0}
    pq = [(0, start)]

    while pq:
        d, u = heapq.heappop(pq)
        if u == target:
            sys.stdout.write(str(d))
            return
        if d > dist.get(u, 10**30):
            continue
        for i in range(n):
            v = list(u)
            v[i] ^= 1
            v = tuple(v)
            w = 0
            for x, c in zip(v, C):
                if x:
                    w += c
            nd = d + w
            if nd < dist.get(v, 10**30):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))

    # Should not happen because graph is connected.
    sys.stdout.write(str(dist.get(target, -1)))

if __name__ == "__main__":
    main()