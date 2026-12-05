import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1 + n]
    B = data[1 + n:1 + 2 * n]
    C = data[1 + 2 * n:1 + 3 * n]
    C = [int(x) for x in C]

    K1 = []  # A=1, B=0 : must flip down
    K2 = []  # A=0, B=1 : must flip up
    K3 = []  # A=1, B=1 : optional flip down+up
    one = b'1'
    for a, b, c in zip(A, B, C):
        if a == one:
            if b == one:
                K3.append(c)
            else:
                K1.append(c)
        elif b == one:
            K2.append(c)

    # Fenwick trees over compressed C values: counts and sums for Sd (K1+flipped) and Su (K2+flipped)
    vals = sorted(set(C))
    m = len(vals)
    cntSd = [0] * (m + 1); sumSd = [0] * (m + 1)
    cntSu = [0] * (m + 1); sumSu = [0] * (m + 1)

    def bit_add(cnt, sm, i, c):
        j = i + 1
        while j <= m:
            cnt[j] += 1
            sm[j] += c
            j += j & -j

    def bit_query(cnt, sm, i):
        # prefix over indices [0..i)
        sc = 0; ss = 0
        j = i
        while j > 0:
            sc += cnt[j]
            ss += sm[j]
            j -= j & -j
        return sc, ss

    for c in K1:
        bit_add(cntSd, sumSd, bisect_left(vals, c), c)
    for c in K2:
        bit_add(cntSu, sumSu, bisect_left(vals, c), c)

    nSd = len(K1); nSu = len(K2)

    # total cost with no K3 flipped:
    # down-phase: flip K1 descending -> cost sum c*rank(0-indexed)
    # up-phase: flip K2 ascending -> cost sum c*(|K2|-rank)
    # untouched K3: charged C*(D+U) in every operation
    K1.sort(reverse=True)
    tot = 0
    for j, c in enumerate(K1):
        tot += c * j
    K2.sort()
    u = len(K2)
    for j, c in enumerate(K2):
        tot += c * (u - j)
    k3sum = sum(K3)
    tot += k3sum * (nSd + nSu)
    best = tot

    # sweep: flip K3 elements in decreasing C order; track total for each count flipped
    K3.sort(reverse=True)
    flipped = 0
    for c in K3:
        i = bisect_left(vals, c)
        cnt_lt, sum_lt = bit_query(cntSd, sumSd, i)
        d_down = c * (nSd - cnt_lt) + sum_lt          # Sd elems >= c, plus sum of < c
        cnt_lt2, sum_lt2 = bit_query(cntSu, sumSu, i)
        d_up = c * (nSu - cnt_lt2 + 1) + sum_lt2      # Su elems >= c, +1 for itself, plus sum of < c
        # T grows by 2; flipped element leaves untouched set; others pay +2C each
        d_unt = -c * (nSd + nSu) + 2 * (k3sum - flipped - c)
        tot += d_down + d_up + d_unt
        if tot < best:
            best = tot
        bit_add(cntSd, sumSd, i, c); nSd += 1
        bit_add(cntSu, sumSu, i, c); nSu += 1
        flipped += c

    sys.stdout.write(str(best) + "\n")

main()