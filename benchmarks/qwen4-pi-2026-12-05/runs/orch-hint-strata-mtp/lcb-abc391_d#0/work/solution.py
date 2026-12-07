import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1

    col_blocks = [[] for _ in range(W + 1)]    # column -> list of (y, id)
    cnt = [0] * (W + 1)
    for i in range(1, N + 1):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        col_blocks[x].append((y, i))
        cnt[x] += 1

    # C = number of global clear events. Each clear removes the bottom block
    # of every column; if any column is empty the bottom row never fills.
    C = min(cnt[1:])

    rank = [0] * (N + 1)                       # 0-indexed rank within column
    # M[j] = max over columns of the original Y of each column's rank-j block
    M = []
    if C > 0:
        for x in range(1, W + 1):
            lst = col_blocks[x]
            lst.sort()
            for r, (y, i) in enumerate(lst):
                rank[i] = r
        M = [max(col_blocks[x][j][0] for x in range(1, W + 1))
             for j in range(C)]

        # Clear times: t_1 = M[0];  t_{j+1} = max(t_j + 1, M[j]).
        # (After clear j at time t, the rank-j block of a column sits at row
        #  max(1, y_j - t) and reaches the bottom row at max(t, y_j - 1);
        #  the next clear happens one tick after the last column lands.)
        clear_times = [0] * C
        t = M[0]
        clear_times[0] = t
        for j in range(1, C):
            t = t + 1 if t + 1 > M[j] else M[j]
            clear_times[j] = t

    Q = int(data[pos]); pos += 1
    out = []
    for _ in range(Q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]); pos += 1
        r = rank[A]
        # rank-r block is removed by clear number r+1 (time clear_times[r]);
        # if r >= C it is never removed.
        out.append("Yes" if r >= C or clear_times[r] > T else "No")
    sys.stdout.buffer.write("\n".join(out).encode())

main()