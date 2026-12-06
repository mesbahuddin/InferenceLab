import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    Ls = [0] * N
    Rs = [0] * N
    for i in range(N):
        Ls[i] = int(data[idx]); Rs[i] = int(data[idx + 1]); idx += 2
    Q = int(data[idx]); idx += 1
    queries = data[idx:idx + Q]

    M = 500000
    # Fenwick tree over difference array D of F, where F(x) = prefix_sum(D, x).
    # Initially F(x) = x, so D(y) = 1 for all y in [1, M].
    # Node i covers (i - lowbit(i), i], sum = lowbit(i) ones.
    tree = [0] * (M + 1)
    for i in range(1, M + 1):
        tree[i] = i & (-i)

    START = 1 << (M.bit_length() - 1)  # highest power of two <= M

    # Difference array for counting how many contest-intervals cover each x.
    diff = [0] * (M + 2)

    for k in range(N):
        L = Ls[k]
        R = Rs[k]
        # lo = smallest x with F(x) >= L  (Fenwick binary lifting search)
        pos = 0
        rem = L
        bit = START
        while bit:
            np_ = pos + bit
            if np_ <= M and tree[np_] < rem:
                rem -= tree[np_]
                pos = np_
            bit >>= 1
        lo = pos + 1
        # hi = largest x with F(x) <= R = (smallest x with F(x) >= R+1) - 1
        pos = 0
        rem = R + 1
        bit = START
        while bit:
            np_ = pos + bit
            if np_ <= M and tree[np_] < rem:
                rem -= tree[np_]
                pos = np_
            bit >>= 1
        hi = pos  # (pos + 1) - 1
        if lo > hi:
            continue
        # F += 1 on [lo, hi]: record interval for final counting,
        # and update Fenwick (D[lo] += 1, D[hi+1] -= 1).
        diff[lo] += 1
        h1 = hi + 1
        if h1 <= M:
            diff[h1] -= 1
        i = lo
        while i <= M:
            tree[i] += 1
            i += i & -i
        if h1 <= M:
            i = h1
            while i <= M:
                tree[i] -= 1
                i += i & -i

    # coverage[x] = number of contest intervals containing x
    coverage = [0] * (M + 2)
    s = 0
    for x in range(1, M + 1):
        s += diff[x]
        coverage[x] = s

    out = []
    for q in queries:
        X = int(q)
        out.append(X + coverage[X])
    sys.stdout.buffer.write(("\n".join(map(str, out)) + "\n").encode())

main()