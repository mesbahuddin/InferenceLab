import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); W = int(data[pos + 1]); pos += 2
    order = []
    for i in range(N):
        x = int(data[pos]); y = int(data[pos + 1]); pos += 2
        order.append((x, y, i))
    order.sort()

    rank = [0] * N
    counts = [0] * (W + 1)
    col_ys = [None] * (W + 1)
    prev_x = -1
    r = 0
    for x, y, i in order:
        if x != prev_x:
            prev_x = x
            r = 1
            col_ys[x] = []
        rank[i] = r
        col_ys[x].append(y)
        counts[x] = r
        r += 1

    # K = number of clearings = min blocks per column
    K = min(counts[x] for x in range(1, W + 1))

    # F[k] = time when bottom row becomes fully filled for the k-th time.
    # M_k = max over columns of the k-th smallest Y.
    # F_1 = M_1 - 1 ; F_k = max(F_{k-1} + 1, M_k - 1) for k >= 2.
    F = [0] * (K + 1)
    f = 0
    for k in range(1, K + 1):
        mk = max(col_ys[x][k - 1] for x in range(1, W + 1))
        if k == 1:
            f = mk - 1
        else:
            f1 = f + 1
            f = f1 if f1 > mk - 1 else mk - 1
        F[k] = f

    Q = int(data[pos]); pos += 1
    out = []
    for _ in range(Q):
        T = int(data[pos]); A = int(data[pos + 1]); pos += 2
        k = rank[A - 1]
        # block A is removed at time F[k] + 1 (if k <= K); exists at T+0.5 iff T <= F[k]
        if k > K or T <= F[k]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()