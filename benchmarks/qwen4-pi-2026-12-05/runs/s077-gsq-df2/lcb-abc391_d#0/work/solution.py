import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1
    W = int(data[p]); p += 1

    ibuckets = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[p]) - 1; p += 1
        y = int(data[p]) - 1; p += 1
        ibuckets[x].append((y, i))

    Q = int(data[p]); p += 1

    # Every clearing removes exactly one block from every column, and within a
    # column removals follow increasing Y.  So the total number of clearings is
    # R = min column size (0 if some column is empty -> nothing ever removed).
    R = min(len(b) for b in ibuckets)

    removal = [0] * N  # removal step; 0 == never removed

    if R > 0:
        for x in range(W):
            ibuckets[x].sort()

        # c_r: step of the r-th clearing (Y stored 0-indexed as height-1)
        # a_1^(x) = Y_1^(x)              (free fall from row Y down to row 1)
        # a_r^(x) = max(c_{r-1}, Y_r^(x)) for r >= 2
        # c_r = 1 + max_x a_r^(x)
        cs = [0] * (R + 1)
        prev = 0
        for r in range(1, R + 1):
            m = prev
            for x in range(W):
                y = ibuckets[x][r - 1][0]
                if y > m:
                    m = y
            c = m + 1
            cs[r] = c
            prev = c

        for x in range(W):
            lst = ibuckets[x]
            for r in range(R):
                removal[lst[r][1]] = cs[r + 1]

    out = []
    ap = out.append
    for _ in range(Q):
        T = int(data[p]); p += 1
        A = int(data[p]) - 1; p += 1
        rm = removal[A]
        ap("Yes" if rm == 0 or T < rm else "No")
    sys.stdout.write("\n".join(out) + "\n")

main()