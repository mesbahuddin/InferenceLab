import heapq, random, subprocess, sys

def brute(n, A, B, C):
    # Dijkstra over 2^n states, start A, goal B; edge: flip i, cost weight(new state)
    start = sum(a*c for a, c in zip(A, C))
    goal = sum(b*c for b, c in zip(B, C))
    if start == goal:
        return 0
    INF = float('inf')
    dist = [INF] * (1 << n)
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == goal:
            return d
        if d > dist[s]:
            continue
        for i in range(n):
            t = s ^ (1 << i)
            w = sum((t >> j) & 1 * C[j] for j in range(n)) if False else 0
            # compute weight properly
            w = 0
            tt = t
            j = 0
            while tt:
                if tt & 1:
                    w += C[j]
                tt >>= 1
                j += 1
            if d + w < dist[t]:
                dist[t] = d + w
                heapq.heappush(pq, (dist[t], t))
    return -1

random.seed(1)
for trial in range(300):
    n = random.randint(1, 10)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, 20) for _ in range(n)]
    bf = brute(n, A, B, C)
    inp = f"{n}\n{' '.join(map(str,A))}\n{' '.join(map(str,B))}\n{' '.join(map(str,C))}\n"
    out = int(subprocess.run([sys.executable, "solution.py"], input=inp, capture_output=True).stdout)
    if bf != out:
        print("MISMATCH", A, B, C, "brute:", bf, "formula:", out)
        break
else:
    print("all random tests match")