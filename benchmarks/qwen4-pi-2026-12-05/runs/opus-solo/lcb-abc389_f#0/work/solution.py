import sys


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    M = 500000
    size = M + 2
    # BIT over difference array of f, f(i) = i initially -> d[i] = 1 for all i
    tree = [0] * (size + 1)
    for i in range(1, size + 1):
        tree[i] = i & (-i)  # BIT of all-ones array
    LOG = 1
    while LOG * 2 <= size:
        LOG *= 2

    idx = 1
    for _ in range(n):
        L = int(data[idx]); R = int(data[idx + 1]); idx += 2
        # largest pos with prefix sum < L
        pos = 0; rem = L - 1; step = LOG
        while step:
            nxt = pos + step
            if nxt <= size and tree[nxt] <= rem:
                pos = nxt
                rem -= tree[nxt]
            step >>= 1
        lo = pos + 1
        # largest pos with prefix sum <= R
        pos = 0; rem = R; step = LOG
        while step:
            nxt = pos + step
            if nxt <= size and tree[nxt] <= rem:
                pos = nxt
                rem -= tree[nxt]
            step >>= 1
        hi = pos
        if lo <= hi:
            i = lo
            while i <= size:
                tree[i] += 1
                i += i & (-i)
            i = hi + 1
            while i <= size:
                tree[i] -= 1
                i += i & (-i)

    # compute full f array once
    # recover prefix sums: f[i] = sum tree; do it via linear reconstruction
    f = [0] * (size + 1)
    for i in range(1, size + 1):
        j = i - (i & (-i))
        f[i] = f[j] + tree[i]
    q = int(data[idx]); idx += 1
    out = []
    for k in range(q):
        out.append(f[int(data[idx + k])])
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
