import sys

def solve_brute():
    """Brute-force tick-by-tick simulator. Same input format as the task.
    Intended only for tiny inputs and small T."""
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    owner = [dict() for _ in range(W + 1)]   # owner[x][row] = block id
    for i in range(1, N + 1):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        owner[x][y] = i
    Q = int(data[pos]); pos += 1
    queries = []
    Tmax = 0
    for _ in range(Q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]); pos += 1
        queries.append((T, A))
        Tmax = max(Tmax, T)

    # simulate, recording the tick at which each block is removed (0 = never)
    removed = [0] * (N + 1)
    for t in range(1, Tmax + 1):
        if all(1 in owner[x] for x in range(1, W + 1)):
            for x in range(1, W + 1):
                b = owner[x][1]
                removed[b] = t
                del owner[x][1]
        for x in range(1, W + 1):
            for y in sorted(owner[x]):
                if y > 1 and (y - 1) not in owner[x]:
                    owner[x][y - 1] = owner[x][y]
                    del owner[x][y]

    out = []
    for (T, A) in queries:
        # block exists at time T+0.5 iff it has not been removed by tick T
        out.append("Yes" if removed[A] == 0 or removed[A] > T else "No")
    sys.stdout.buffer.write("\n".join(out).encode())

solve_brute()