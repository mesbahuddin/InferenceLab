import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    Ls = [0] * n
    Rs = [0] * n
    for i in range(n):
        Ls[i] = int(data[idx]); Rs[i] = int(data[idx + 1]); idx += 2
    q = int(data[idx]); idx += 1
    pairs = sorted((int(data[idx + j]), j) for j in range(q))
    xs = [p[0] for p in pairs]
    order = [p[1] for p in pairs]

    # diff[i] = xs[i] - xs[i-1]; value at sorted position i = prefix sum of diff.
    # Since the map x -> x + [L<=x<=R] is non-decreasing, the sorted order of
    # query ratings is preserved; each contest adds +1 to a contiguous rank range.
    diff = [0] * q
    for i in range(q):
        diff[i] = xs[i] - (xs[i - 1] if i else 0)

    tree = [0] * (q + 1)
    for i in range(1, q + 1):
        tree[i] += diff[i - 1]
        j = i + (i & -i)
        if j <= q:
            tree[j] += tree[i]

    LOG = 1
    while (LOG << 1) <= q:
        LOG <<= 1

    for i in range(n):
        L = Ls[i]; R1 = Rs[i] + 1
        # first sorted position whose value >= L (Fenwick descent)
        k = 0; rem = L; m = LOG
        while m:
            nk = k + m
            if nk <= q and tree[nk] < rem:
                k = nk; rem -= tree[nk]
            m >>= 1
        if k >= q:
            continue
        # first sorted position whose value >= R+1
        k2 = 0; rem = R1; m = LOG
        while m:
            nk = k2 + m
            if nk <= q and tree[nk] < rem:
                k2 = nk; rem -= tree[nk]
            m >>= 1
        if k2 <= k:
            continue
        # range add +1 over ranks [k, k2-1]
        diff[k] += 1
        if k2 < q:
            diff[k2] -= 1
        j = k + 1
        while j <= q:
            tree[j] += 1
            j += j & -j
        if k2 < q:
            j = k2 + 1
            while j <= q:
                tree[j] -= 1
                j += j & -j

    out = [0] * q
    v = 0
    for j in range(q):
        v += diff[j]
        out[order[j]] = v
    sys.stdout.write('\n'.join(map(str, out)) + '\n')

main()