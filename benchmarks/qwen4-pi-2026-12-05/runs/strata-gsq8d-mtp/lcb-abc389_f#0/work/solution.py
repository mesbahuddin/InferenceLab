import sys
import numpy as np


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    vals = np.fromiter(map(int, data), dtype=np.int64, count=len(data))

    # vals layout: [n, L1, R1, L2, R2, ..., Ln, Rn, Q, X1, ..., Xq]
    L = vals[1:2 * n + 1:2]
    R = vals[2:2 * n + 2:2]
    q = int(vals[2 * n + 1])
    Xs = vals[2 * n + 2:2 * n + 2 + q]

    # G_i(x) = rating after contests 1..i when starting from x.
    # G is non-decreasing; contest i adds +1 exactly on the x-interval
    # [a_i, b_i] = preimage of [L_i, R_i] under G_{i-1}.
    # Sqrt-decomposition over x with per-block lazy adds.
    M = 500001                      # max starting rating (R <= 5e5, G(M) = M)
    B = 1024                        # block size
    nb = M // B + 1

    base = np.arange(M + 1, dtype=np.int64)   # G(x) = base[x] + add[x // B]
    add = np.zeros(nb, dtype=np.int64)
    ends = np.minimum(np.arange(nb) * B + B - 1, M)
    lastval = base[ends].copy()               # lastval[j] = G at end of block j (non-decreasing)

    ss = np.searchsorted
    for i in range(n):
        Lv = int(L[i])
        Rv = int(R[i]) + 1

        # a = min x with G(x) >= Lv
        j = ss(lastval, Lv, 'left')
        s = j * B
        a = s + int(ss(base[s:ends[j] + 1], Lv - add[j], 'left'))

        # c = min x with G(x) >= R+1 ; b = c - 1
        j2 = ss(lastval, Rv, 'left')
        s2 = j2 * B
        c = s2 + int(ss(base[s2:ends[j2] + 1], Rv - add[j2], 'left'))
        b = c - 1

        if a <= b:
            # add +1 to G on [a, b]
            ba = a // B
            bb = b // B
            if ba == bb:
                base[a:b + 1] += 1
                lastval[ba] = base[ends[ba]] + add[ba]
            else:
                base[a:ba * B + B] += 1
                base[bb * B:b + 1] += 1
                if bb > ba + 1:
                    add[ba + 1:bb] += 1
                    lastval[ba + 1:bb] += 1
                lastval[ba] = base[ends[ba]] + add[ba]
                lastval[bb] = base[ends[bb]] + add[bb]

    res = base[Xs] + add[Xs // B]
    sys.stdout.write('\n'.join(map(str, res.tolist())) + '\n')


main()