import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1

    cols = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[pos]) - 1; pos += 1
        y = int(data[pos]); pos += 1
        cols[x].append((y, i))

    # Sort each column by height; record each block's 0-based rank from bottom.
    rank = [0] * N
    counts = [0] * W
    for x in range(W):
        col = cols[x]
        col.sort()
        counts[x] = len(col)
        for r in range(len(col)):
            rank[col[r][1]] = r

    K = min(counts)          # total number of deletions ever
    M = [0] * K              # M[k] = max over columns of (k+1)-th smallest height
    for x in range(W):
        col = cols[x]
        for k in range(K):
            y = col[k][0]
            if y > M[k]:
                M[k] = y

    # Death time of the (k+1)-th block of every column:
    # D_0 = 1, D_{k} = max(M[k], D_{k-1})  (non-decreasing running max)
    D = [0] * K
    d = 1
    for k in range(K):
        if M[k] > d:
            d = M[k]
        D[k] = d

    Q = int(data[pos]); pos += 1
    out = []
    for _ in range(Q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]) - 1; pos += 1
        j = rank[A]           # 0-based rank; dies at D[rank] if rank < K
        if rank[A] >= K or D[rank[A]] > T:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()