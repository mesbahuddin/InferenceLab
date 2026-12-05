import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    W = int(data[idx]); idx += 1

    cols = [[] for _ in range(W + 1)]
    for i in range(1, N + 1):
        x = int(data[idx]); idx += 1
        y = int(data[idx]); idx += 1
        cols[x].append((y, i))

    # If any column is empty, the bottom row can never be completely filled,
    # so no block is ever removed.
    if any(not cols[x] for x in range(1, W + 1)):
        Q = int(data[idx]); idx += 1
        out = []
        for _ in range(Q):
            idx += 2  # skip T and A
            out.append("Yes")
        sys.stdout.buffer.write(("\n".join(out) + "\n").encode())
        return

    # Sort each column by Y; record each block's rank within its column.
    ranks = [0] * (N + 1)
    K = min(len(cols[x]) for x in range(1, W + 1))
    D = [0] * (K + 1)  # D[k] = clear step of the k-th event = max over columns of k-th smallest Y
    for x in range(1, W + 1):
        col = cols[x]
        col.sort()
        for k in range(1, len(col) + 1):
            y = col[k - 1][0]
            ranks[col[k - 1][1]] = k
            if k <= K and y > D[k]:
                D[k] = y

    Q = int(data[idx]); idx += 1
    out = []
    for _ in range(Q):
        T = int(data[idx]); idx += 1
        A = int(data[idx]); idx += 1
        k = ranks[A]
        if k <= K and T >= D[k]:
            out.append("No")
        else:
            out.append("Yes")
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode())

main()