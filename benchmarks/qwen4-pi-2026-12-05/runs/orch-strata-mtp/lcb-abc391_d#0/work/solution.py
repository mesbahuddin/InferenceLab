import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    W = int(data[idx]); idx += 1

    # group blocks by column
    cols = [[] for _ in range(W)]
    rank = [0] * (N + 1)
    for i in range(1, N + 1):
        x = int(data[idx]); idx += 1
        y = int(data[idx]); idx += 1
        cols[x - 1].append((y, i))

    for c in range(W):
        cols[c].sort()
        for k, (y, i) in enumerate(cols[c]):
            rank[i] = k + 1

    # M = min block count over columns
    M = min(len(c) for c in cols)

    # D[k] = max over columns of Y of k-th lowest block (k=1..M)
    D = [0] * (M + 1)
    for c in range(W):
        col = cols[c]
        for k in range(1, M + 1):
            y = col[k - 1][0]
            if y > D[k]:
                D[k] = y

    Q = int(data[idx]); idx += 1
    out = []
    for _ in range(Q):
        T = int(data[idx]); idx += 1
        A = int(data[idx]); idx += 1
        r = rank[A]
        if r <= M and T >= D[r]:
            out.append("No")
        else:
            out.append("Yes")
    sys.stdout.write("\n".join(out) + "\n")

main()