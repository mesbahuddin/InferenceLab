import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1
    W = int(data[p]); p += 1
    X = [0] * N
    Y = [0] * N
    counts = [0] * (W + 1)
    for i in range(N):
        x = int(data[p]); y = int(data[p + 1]); p += 2
        X[i] = x; Y[i] = y
        counts[x] += 1

    c_min = min(counts[1:W + 1])

    # Sort blocks by (column, Y) to compute rank within column and F[k]
    order = sorted(range(N), key=lambda i: (X[i], Y[i]))
    rank = [0] * N
    F = [0] * (N + 1)  # F[k] = max Y among rank-k blocks
    cnt = 0
    prevx = -1
    for i in order:
        if X[i] != prevx:
            cnt = 0
            prevx = X[i]
        cnt += 1
        rank[i] = cnt
        if Y[i] > F[cnt]:
            F[cnt] = Y[i]

    Q = int(data[p]); p += 1
    out = []
    for _ in range(Q):
        T = int(data[p]); A = int(data[p + 1]); p += 2
        k = rank[A - 1]
        if k > c_min or T < F[k]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()