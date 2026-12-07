import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); W = int(data[idx + 1]); idx += 2
    colB = [[] for _ in range(W)]
    for i in range(N):
        X = int(data[idx]); Y = int(data[idx + 1]); idx += 2
        colB[X - 1].append((Y, i))
    Q = int(data[idx]); idx += 1
    Ts = [0] * Q
    As = [0] * Q
    for j in range(Q):
        Ts[j] = int(data[idx]); As[j] = int(data[idx + 1]) - 1; idx += 2

    out = []
    # If some column is empty, the bottom row never becomes full -> no block is ever removed.
    if any(len(c) == 0 for c in colB):
        sys.stdout.write("\n".join(["Yes"] * Q) + "\n")
        return

    for c in colB:
        c.sort()
    k = [len(c) for c in colB]
    minlen = min(k)
    colY = [[y for (y, _) in c] for c in colB]

    # C[j] = time step of the j-th full-row clear (removes the j-th-from-bottom block of every column).
    C = [0] * (minlen + 1)
    C[1] = max(c[0] for c in colY)  # max over columns of (y1 - 1) + 1
    for i in range(2, minlen + 1):
        lim = C[i - 1] - i + 1
        mx = -1
        for x in range(W):
            c = colY[x]
            # H = stack height just before clear i-1 is 1 + #{m >= i : Y_m - m <= lim};
            # Y_m - m is nondecreasing in m, so binary search the prefix.
            lo = i - 1
            hi = len(c) - 1
            a, b = lo, hi
            while a < b:
                mid = (a + b + 1) // 2
                if c[mid] - mid - 1 <= lim:
                    a = mid
                else:
                    b = mid - 1
            cnt = a - lo + 1 if c[a] - a - 1 <= lim else 0
            # arrival of i-th block at the bottom row:
            #   stack height >= 2 -> it sits on row 2 and drops during the clear step
            #   stack height == 1 -> it is in free fall and reaches row 1 at Y_i - 1
            arr = C[i - 1] if cnt >= 1 else c[i - 1] - 1
            if arr > mx:
                mx = arr
        C[i] = mx + 1

    # rank of each block from the bottom of its column (1-indexed)
    rank = [0] * N
    for c in colB:
        for r, (_, i) in enumerate(c):
            rank[i] = r + 1

    res = []
    for j in range(Q):
        r = rank[As[j]]
        if r <= minlen and Ts[j] >= C[r]:
            res.append("No")
        else:
            res.append("Yes")
    sys.stdout.write("\n".join(res) + "\n")

main()