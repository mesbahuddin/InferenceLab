import sys


def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1
    M = 500001  # possible starting ratings 0..500000 (queries use 1..500000)

    try:
        import numpy as np
    except Exception:
        np = None

    if np is not None:
        # Block decomposition over starting ratings x = 0..M-1.
        # Current rating r(x) = base[x] + lazy[x // B] is non-decreasing in x.
        # For contest [L, R], the matching x's form one contiguous interval
        # [a, b] (binary search via searchsorted); apply +1 on it.
        B = 512
        SH = 9
        nb = (M + B - 1) >> SH
        size = nb << SH
        base = np.empty(size, dtype=np.int64)
        base[:M] = np.arange(M, dtype=np.int64)
        if size > M:
            base[M:] = -(1 << 40)
        lazy = np.zeros(nb, dtype=np.int64)
        # bend[k] = r at the last real element of block k (monotone in k)
        ends = np.minimum((np.arange(nb) + 1) << SH, M) - 1
        bend = base[ends]

        ss = np.searchsorted
        for _ in range(N):
            L = int(data[p]); R = int(data[p + 1]); p += 2
            # a = first x with r(x) >= L
            kb = ss(bend, L)
            if kb == nb:
                continue
            e = (kb + 1) << SH
            seg = base[kb << SH: e if e <= M else M]
            a = (kb << SH) + ss(seg, L - lazy[kb])
            # b = last x with r(x) <= R  (first x with r(x) > R, minus 1)
            kb2 = ss(bend, R + 1)
            if kb2 == nb:
                b = M - 1
            else:
                e2 = (kb2 + 1) << SH
                seg2 = base[kb2 << SH: e2 if e2 <= M else M]
                b = (kb2 << SH) + ss(seg2, R + 1 - lazy[kb2]) - 1
            if a > b:
                continue
            ka = a >> SH
            kb3 = b >> SH
            if ka == kb3:
                base[a:b + 1] += 1
            else:
                base[a:(ka + 1) << SH] += 1
                if kb3 > ka + 1:
                    lazy[ka + 1:kb3] += 1
                    bend[ka + 1:kb3] += 1
                base[kb3 << SH:b + 1] += 1
            # refresh block-end values for the two partially updated blocks
            e = (ka + 1) << SH
            bend[ka] = base[e - 1 if e <= M else M - 1] + lazy[ka]
            e = (kb3 + 1) << SH
            bend[kb3] = base[e - 1 if e <= M else M - 1] + lazy[kb3]

        final = base[:M] + np.repeat(lazy, B)[:M]
        Q = int(data[p]); p += 1
        qarr = np.fromiter(map(int, data[p:p + Q]), dtype=np.int64, count=Q)
        res = final[qarr]
        sys.stdout.write('\n'.join(map(str, res.tolist())) + '\n')
    else:
        # Fallback: Fenwick tree over difference array of s(x) = #matches.
        # r(x) = x + S(x) is monotone; find interval bounds by BIT descent.
        n = 500000
        tree = [0] * (n + 1)
        D = [0] * (n + 2)
        for _ in range(N):
            L = int(data[p]); R = int(data[p + 1]); p += 2
            # a = first x with x + S(x) >= L  (largest pos with T(pos) < L, +1)
            pos = 0; acc = 0; bit = 1 << 18
            while bit:
                q = pos + bit
                if q <= n:
                    t = acc + tree[q]
                    if q + t < L:
                        pos = q; acc = t
                bit >>= 1
            a = pos + 1
            if a > n:
                continue
            # b = largest x with x + S(x) <= R
            pos = 0; acc = 0; bit = 1 << 18
            while bit:
                q = pos + bit
                if q <= n:
                    t = acc + tree[q]
                    if q + t <= R:
                        pos = q; acc = t
                bit >>= 1
            b = pos
            if b < a:
                continue
            D[a] += 1
            D[b + 1] -= 1
            i = a
            while i <= n:
                tree[i] += 1
                i += i & -i
            i = b + 1
            while i <= n:
                tree[i] -= 1
                i += i & -i
        Q = int(data[p]); p += 1
        f = list(range(n + 1))
        s = 0
        for x in range(1, n + 1):
            s += D[x]
            f[x] = x + s
        out = []
        ap = out.append
        for _ in range(Q):
            ap(f[int(data[p])]); p += 1
        sys.stdout.write('\n'.join(map(str, out)) + '\n')


main()