import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    W = int(data[idx]); idx += 1

    cols = [[] for _ in range(W + 1)]  # 1-indexed by column
    for i in range(1, N + 1):
        x = int(data[idx]); idx += 1
        y = int(data[idx]); idx += 1
        cols[x].append((y, i))

    # Sort each column by Y; compute rank (1-indexed) of each block within its column
    rank = [0] * (N + 1)
    for x in range(1, W + 1):
        col = cols[x]
        col.sort()
        for r, (y, i) in enumerate(col, 1):
            rank[i] = r

    R = min(len(cols[x]) for x in range(1, W + 1))

    # M[k] = removal time (step) of the k-th block of every column, k = 1..R
    M = [0] * (R + 1)
    if R > 0:
        ymax = [0] * R
        for x in range(1, W + 1):
            col = cols[x]
            for k in range(R):
                if col[k][0] > ymax[k]:
                    ymax[k] = col[k][0]
        prev = 0
        for k in range(1, R + 1):
            prev = prev + 1
            if ymax[k - 1] > prev:
                prev = ymax[k - 1]
            M[k] = prev

    Q = int(data[idx]); idx += 1
    out = []
    for _ in range(Q):
        T = int(data[idx]); idx += 1
        A = int(data[idx]); idx += 1
        r = rank[A]
        if r > R or T < M[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()