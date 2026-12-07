import sys


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); W = int(data[pos + 1]); pos += 2

    cols = [[] for _ in range(W)]
    rank_of = [0] * (N + 1)
    for i in range(1, N + 1):
        x = int(data[pos]); y = int(data[pos + 1]); pos += 2
        cols[x - 1].append((y, i))

    Q = int(data[pos]); pos += 1
    qT = data[pos:pos + 2 * Q:2]
    qA = list(map(int, data[pos + 1:pos + 2 * Q:2]))

    # If any column is empty, the bottom row can never be full: no removals ever.
    empty = False
    for c in cols:
        if not c:
            empty = True
            break
    if empty:
        sys.stdout.buffer.write(b"Yes\n" * Q)
        return

    for c in cols:
        c.sort()
        for r, (y, i) in enumerate(c, 1):
            rank_of[i] = r

    m = min(len(c) for c in cols)

    # G_r = max(Y_r, G_{r-1} + 1) with Y_r = max over columns of r-th smallest Y.
    # Work is O(W * m) <= O(N) since m <= size of every column.
    G = [0] * (m + 1)
    gprev = 0
    for r in range(1, m + 1):
        Y = 0
        for c in cols:
            y = c[r - 1][0]
            if y > Y:
                Y = y
        g = gprev + 1
        if Y > g:
            g = Y
        G[r] = g
        gprev = g

    out = []
    ap = out.append
    for t, a in zip(qT, qA):
        r = rank_of[a]
        # blocks with rank > m are never removed (some column runs empty first)
        ap("Yes" if r > m or G[r] > int(t) else "No")
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode())


main()