import sys


def main():
    data = sys.stdin.buffer.read().split()
    ptr = 0
    n = int(data[ptr]); ptr += 1

    V = 500000
    NB = V.bit_length()          # 19 for V = 5e5
    N2 = 1 << NB                 # padded Fenwick size (>= V)
    HIGH = 1 << (NB - 1)         # top bit used in the Fenwick descent

    ls = list(map(int, data[1:1 + 2 * n:2]))
    rs = list(map(int, data[2:2 + 2 * n:2]))
    ptr = 1 + 2 * n
    q = int(data[ptr]); ptr += 1
    qraw = data[ptr:ptr + q]

    if n:
        lo, hi = min(ls), max(rs)
        if lo > V:
            # no reachable rating can ever trigger a contest
            sys.stdout.write("\n".join(map(str, map(int, qraw))) + "\n")
            return

    # Fenwick tree over d[1..N2] where d[x] = g[x] - g[x-1], g[x] = x initially.
    # tree[i] = sum of d over (i - lowbit(i), i]  =  #{x in range, x <= V}
    tree = [0] * (N2 + 1)
    for i in range(1, N2 + 1):
        lb = i & (-i)
        v = (i if i < V else V) - (i - lb)
        tree[i] = v if v > 0 else 0

    dd = [0] * (V + 2)   # accumulated deltas, used for the final reconstruction

    for L, R in zip(ls, rs):
        ra = L           # remaining amount needed for "first x with g[x] >= L"
        rc = R + 1       # ... and for "first x with g[x] >= R+1"
        pa = 0
        pc = 0
        bm = HIGH
        while bm:
            t = pa + bm
            v = tree[t]
            if v < ra:
                ra -= v
                pa = t
            t = pc + bm
            v = tree[t]
            if v < rc:
                rc -= v
                pc = t
            bm >>= 1
        a = pa + 1
        c = pc + 1
        if a <= V and c > a:
            # g[x] += 1 for x in [a, c-1]
            dd[a] += 1
            i = a
            while i <= N2:
                tree[i] += 1
                i += i & (-i)
            if c <= V:
                dd[c] -= 1
                i = c
                while i <= N2:
                    tree[i] -= 1
                    i += i & (-i)

    # g[x] = x + prefix_sum(dd[1..x])
    try:
        import numpy as np
        base = np.arange(1, V + 1, dtype=np.int64)
        g = base + np.cumsum(np.array(dd[1:V + 1], dtype=np.int64))
        qa = np.array(list(map(int, qraw)), dtype=np.int64)
        ans = g[qa - 1]
        sys.stdout.write("\n".join(map(str, ans.tolist())) + "\n")
    except ImportError:
        acc = 0
        g = [0] * (V + 1)
        for x in range(1, V + 1):
            acc += dd[x]
            g[x] = x + acc
        out = []
        for s in qraw:
            out.append(str(g[int(s)]))
        sys.stdout.write("\n".join(out) + "\n")


main()