import sys
import numpy as np


def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1

    M = 500000            # domain of starting ratings 1..M
    SZ = 1 << 19          # padded Fenwick size (524288 > M)
    K = SZ >> 1           # top bit for descent (pos+k never exceeds SZ)

    # Fenwick tree over diff array a[1..M]; a[y]=1 iff cur[y] > cur[y-1].
    # cur[x] = prefix sum of a = current rating starting from x.
    # Initially cur[x] = x, so a[y] = 1 for y <= M, 0 beyond.
    tree = [0] * (SZ + 1)
    for i in range(1, SZ + 1):
        lb = i & -i
        lo = i - lb + 1
        hi = i if i < M else M
        if hi >= lo:
            tree[i] = hi - lo + 1

    d = [1] * (M + 2)     # plain copy of diff values for final cumsum

    tree_l = tree
    for _ in range(n):
        L = int(data[idx]); R = int(data[idx + 1]); idx += 2

        # a = first x with cur[x] >= L
        pos = 0
        rem = L
        k = K
        while k:
            nxt = pos + k
            if tree_l[nxt] < rem:
                rem -= tree_l[nxt]
                pos = nxt
            k >>= 1
        a = pos + 1
        if a > M:
            continue  # no rating reaches L

        # b1 = first x with cur[x] >= R+1 ; range of hits is [a, b1-1]
        pos = 0
        rem = R + 1
        k = K
        while k:
            nxt = pos + k
            if tree_l[nxt] < rem:
                rem -= tree_l[nxt]
                pos = nxt
            k >>= 1
        b1 = pos + 1

        if a >= b1:
            continue  # empty range, no contest hit

        # range add +1 on cur over [a, min(b1, M+1)-1]
        # diff[a] += 1
        d[a] += 1
        i = a
        while i <= SZ:
            tree_l[i] += 1
            i += i & -i
        if b1 <= M:
            d[b1] -= 1
            i = b1
            while i <= SZ:
                tree_l[i] -= 1
                i += i & -i

    q = int(data[idx]); idx += 1
    arr = np.array(d[1:M + 1], dtype=np.int64)
    cs = np.cumsum(arr)   # cs[x-1] = final cur[x]
    qs = np.fromiter(map(int, data[idx:idx + q]), dtype=np.int64, count=q)
    res = cs[qs - 1]
    sys.stdout.buffer.write('\n'.join(map(str, res.tolist())).encode())
    sys.stdout.buffer.write(b'\n')


main()