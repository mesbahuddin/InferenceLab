import sys


def main():
    data = sys.stdin.buffer.read().split()
    it = iter(data)
    N = int(next(it))
    W = int(next(it))
    X = [0] * N
    Y = [0] * N
    for i in range(N):
        X[i] = int(next(it))
        Y[i] = int(next(it))
    Q = int(next(it))
    T = [0] * Q
    A = [0] * Q
    for j in range(Q):
        T[j] = int(next(it))
        A[j] = int(next(it)) - 1  # 0-based

    # Group blocks by column, sorted by row ascending (lowest index first)
    columns = [[] for _ in range(W + 1)]  # 1-based column index
    for i in range(N):
        columns[X[i]].append((Y[i], i))
    m_col = [0] * (W + 1)
    index = [0] * N  # 1-based position in its column's sorted-by-row list
    for c in range(1, W + 1):
        lst = columns[c]
        lst.sort(key=lambda p: p[0])
        m_col[c] = len(lst)
        for pos, (y, i) in enumerate(lst, start=1):
            index[i] = pos

    # Number of removal events = min over all columns of block count
    E = W  # start with big value
    for c in range(1, W + 1):
        if m_col[c] < E:
            E = m_col[c]
    # E = min m_c (0 if any column empty)

    # max row of index-k blocks per k
    M = [0] * (E + 1)
    for i in range(N):
        idx = index[i]
        if idx <= E:
            if Y[i] > M[idx]:
                M[idx] = Y[i]

    # Removal time of each index k (global time step at which the k-th removal happens)
    t = [0] * (E + 1)
    t[0] = 0
    for k in range(1, E + 1):
        t[k] = max(M[k], t[k - 1] + 1)

    out = []
    for j in range(Q):
        i = A[j]
        idx = index[i]
        if idx > E:
            out.append("Yes")
        else:
            if T[j] < t[idx]:
                out.append("Yes")
            else:
                out.append("No")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
