import sys

def main():
    data = sys.stdin.buffer.read().split()
    ptr = 0
    n = int(data[ptr]); ptr += 1
    Ls = [0] * n
    Rs = [0] * n
    for i in range(n):
        Ls[i] = int(data[ptr]); Rs[i] = int(data[ptr + 1]); ptr += 2
    q = int(data[ptr]); ptr += 1
    queries = data[ptr:ptr + q]

    # Distinct starting ratings; ratings of units stay non-decreasing in X order,
    # and a contest [L,R] hits a contiguous block of these units.
    xs = sorted(set(map(int, queries)))
    m = len(xs)

    # d[i] = rating_i - rating_{i-1} (rating_0 = 0), so rating_i = prefix_sum(d, i).
    # A hit on units [lo, hi] is: d[lo] += 1, d[hi+1] -= 1 (d stays >= 0).
    d = [0] * (m + 2)
    prev = 0
    for i in range(m):
        x = xs[i]
        d[i + 1] = x - prev
        prev = x

    # Fenwick tree over d for "first index with prefix >= T" searches.
    tree = [0] * (m + 1)
    for i in range(1, m + 1):
        tree[i] += d[i]
        j = i + (i & -i)
        if j <= m:
            tree[j] += tree[i]

    pw0 = 1 << (m.bit_length() - 1)

    for ci in range(n):
        L = Ls[ci]
        R1 = Rs[ci] + 1
        # lo = first index with rating >= L
        pos = 0; rem = L; pw = pw0
        while pw:
            nxt = pos + pw
            if nxt <= m and tree[nxt] < rem:
                rem -= tree[nxt]
                pos = nxt
            pw >>= 1
        lo = pos + 1
        if lo > m:
            continue
        # hi = last index with rating <= R  (= first index with rating >= R+1, minus 1)
        pos = 0; rem = R1; pw = pw0
        while pw:
            nxt = pos + pw
            if nxt <= m and tree[nxt] < rem:
                rem -= tree[nxt]
                pos = nxt
            pw >>= 1
        hi = pos
        if lo <= hi:
            d[lo] += 1
            i = lo
            while i <= m:
                tree[i] += 1
                i += i & -i
            if hi < m:
                h = hi + 1
                d[h] -= 1
                i = h
                while i <= m:
                    tree[i] -= 1
                    i += i & -i

    run = 0
    final = {}
    for i in range(m):
        run += d[i + 1]
        final[xs[i]] = run

    res = []
    for qb in queries:
        res.append(final[int(qb)])
    sys.stdout.write('\n'.join(map(str, res)) + '\n')

main()