import sys
import numpy as np


def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1
    arr = np.fromiter(map(int, data[p:p + 2 * N]), dtype=np.int64, count=2 * N)
    p += 2 * N
    Ls = arr[0::2].tolist()
    Rs = arr[1::2].tolist()
    Qn = int(data[p]); p += 1
    X = np.fromiter(map(int, data[p:p + Qn]), dtype=np.int64, count=Qn)

    # suffix min of L, suffix max of R
    sminL = np.minimum.accumulate(Ls[::-1])[::-1].tolist()
    smaxR = np.maximum.accumulate(Rs[::-1])[::-1].tolist()
    INF = 1 << 62
    sminL.append(INF)
    smaxR.append(-1)

    # sort queries by starting rating; the rating function of the sorted
    # queries stays non-decreasing forever (a contest affects a contiguous
    # range of the sorted order), which lets us use a blocked lazy structure.
    order = np.argsort(X, kind='stable')
    vals = np.ascontiguousarray(X[order])   # base values (block lazy excluded)
    idxs = order                            # original query indices
    n = Qn

    BS = 4096
    shift = 12
    nb = (n + BS - 1) >> shift
    lazy = np.zeros(nb, dtype=np.int64)
    ends = [min((b + 1) << shift, n) for b in range(nb)]
    bviews = [vals[s:e] for s, e in zip((b << shift for b in range(nb)), ends)]
    # block max == last element of the (sorted) block
    eff = np.empty(nb, dtype=np.int64)
    for b in range(nb):
        eff[b] = vals[ends[b] - 1]

    ans = np.empty(n, dtype=np.int64)
    lo_ptr = 0   # unanswered window [lo_ptr, hi_ptr) in sorted order
    hi_ptr = n
    ss = np.searchsorted

    for i in range(N):
        # --- finish queries that can never be touched by contests i..N-1 ---
        if lo_ptr < hi_ptr:
            si = sminL[i]
            if int(vals[lo_ptr]) + int(lazy[lo_ptr >> shift]) < si:
                bb = int(ss(eff, si))
                if bb >= nb:
                    c = n
                else:
                    c = (bb << shift) + int(ss(bviews[bb], si - int(lazy[bb])))
                e2 = c if c < hi_ptr else hi_ptr
                a = lo_ptr
                while a < e2:
                    b2 = a >> shift
                    ee = ends[b2]
                    if ee > e2:
                        ee = e2
                    ans[idxs[a:ee]] = vals[a:ee] + int(lazy[b2])
                    a = ee
                lo_ptr = e2
            sr = smaxR[i] + 1
            if int(vals[hi_ptr - 1]) + int(lazy[(hi_ptr - 1) >> shift]) >= sr:
                bb = int(ss(eff, sr))
                if bb >= nb:
                    c = n
                else:
                    c = (bb << shift) + int(ss(bviews[bb], sr - int(lazy[bb])))
                cc = c if c > lo_ptr else lo_ptr
                if cc < hi_ptr:
                    a = cc
                    while a < hi_ptr:
                        b2 = a >> shift
                        ee = ends[b2]
                        if ee > hi_ptr:
                            ee = hi_ptr
                        ans[idxs[a:ee]] = vals[a:ee] + int(lazy[b2])
                        a = ee
                    hi_ptr = cc
        # --- apply contest i: +1 to every query whose rating is in [Li, Ri] ---
        Li = Ls[i]
        bb = int(ss(eff, Li))
        if bb < nb:
            lo = (bb << shift) + int(ss(bviews[bb], Li - int(lazy[bb])))
            Ri1 = Rs[i] + 1
            bh = int(ss(eff, Ri1))
            if bh < nb:
                hi = (bh << shift) + int(ss(bviews[bh], Ri1 - int(lazy[bh])))
            else:
                hi = n
            if lo < hi:
                blk1 = lo >> shift
                blk2 = (hi - 1) >> shift
                if blk1 == blk2:
                    vals[lo:hi] += 1
                    if hi == ends[blk1]:
                        eff[blk1] += 1
                else:
                    vals[lo:ends[blk1]] += 1
                    eff[blk1] += 1
                    if blk2 > blk1 + 1:
                        lazy[blk1 + 1:blk2] += 1
                        eff[blk1 + 1:blk2] += 1
                    vals[blk2 << shift:hi] += 1
                    if hi == ends[blk2]:
                        eff[blk2] += 1

    # remaining queries finish at their current rating
    a = lo_ptr
    while a < hi_ptr:
        b2 = a >> shift
        ee = ends[b2]
        if ee > hi_ptr:
            ee = hi_ptr
        ans[idxs[a:ee]] = vals[a:ee] + int(lazy[b2])
        a = ee

    sys.stdout.buffer.write('\n'.join(map(str, ans.tolist())).encode())


main()