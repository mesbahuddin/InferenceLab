import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    W = int(data[idx]); idx += 1

    cols = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[idx]) - 1; idx += 1
        y = int(data[idx]); idx += 1
        cols[x].append((y, i))

    Q = int(data[idx]); idx += 1
    queries = []
    for _ in range(Q):
        T = int(data[idx]); idx += 1
        A = int(data[idx]) - 1; idx += 1
        queries.append((T, A))

    # If any column is empty, the bottom row can never be full -> nothing removed.
    for c in cols:
        if not c:
            sys.stdout.write("\n".join("Yes" for _ in range(Q)) + "\n")
            return

    for c in cols:
        c.sort()

    rem = [-1] * N  # removal step; -1 = never removed

    # Round 1: each column's bottom block reaches row 1 at step Y-1;
    # bottom row full at time max(Y_min)-0.5+... -> cleared at step s.
    s = 0
    for c in cols:
        if c[0][0] > s:
            s = c[0][0]
    for c in cols:
        rem[c[0][1]] = s

    # Subsequent rounds: next block of each column is at row r just before
    # step s (resting at row 2, or mid-free-fall at Y - (s-1)).
    # It lands at step s + r - 2; row full then -> cleared at step s + r - 1.
    k = 1
    while True:
        m = 0
        complete = True
        for c in cols:
            if k < len(c):
                v = c[k][0] - s + 1
                if v < 2:
                    v = 2
                if v > m:
                    m = v
            else:
                complete = False
                break
        if not complete:
            break
        s = s + m - 1
        for c in cols:
            rem[c[k][1]] = s
        k += 1

    out = []
    for T, A in queries:
        r = rem[A]
        out.append("Yes" if (r == -1 or r > T) else "No")
    sys.stdout.write("\n".join(out) + "\n")

main()