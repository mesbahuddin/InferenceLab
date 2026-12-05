import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    B = list(map(int, data[1+n:1+2*n]))
    C = list(map(int, data[1+2*n:1+3*n]))

    s_a = sum(A[i]*C[i] for i in range(n))
    P = []; Q = []; R = []
    for i in range(n):
        if A[i] != B[i]:
            (P if A[i] == 1 else Q).append(C[i])
        elif A[i] == 1:
            R.append(C[i])

    p = len(P); q = len(Q); r = len(R)
    P.sort(); Q.sort(); R.sort()          # ascending
    preP = [0]*(p+1); preQ = [0]*(q+1); preR = [0]*(r+1)
    for i in range(p): preP[i+1] = preP[i] + P[i]
    for i in range(q): preQ[i+1] = preQ[i] + Q[i]
    for i in range(r): preR[i+1] = preR[i] + R[i]
    sumP = preP[p]; sumQ = preQ[q]; sumR = preR[r]

    def gt_stats(arr, pre, c):
        """return (count_gt, sum_gt) among elements > c"""
        k = bisect_right(arr, c)   # elements <= c are arr[:k]
        cnt = len(arr) - k
        s = pre[len(arr)] - pre[k]
        return cnt, s

    # cost(0): E empty
    # D = P (desc), weights T..1 with T=p+q; N = sum (T-k+1) d_k
    # V = Q (desc), weight = rank j (largest->1)
    T0 = p + q
    negs = sorted(P, reverse=True)
    cost = T0 * s_a
    for k, v in enumerate(negs):
        cost -= (T0 - k) * v
    poss = sorted(Q)          # ascending; k-th gets weight q-k... recompute: desc rank j weight j
    # positives: descending v_j weight j  => sum over Q: sort desc, weight = rank
    qdesc = sorted(Q, reverse=True)
    Pcost = 0
    for j, v in enumerate(qdesc):   # j 0-indexed rank j+1
        Pcost += (j+1) * v
    cost += Pcost

    best = cost
    # incremental: add R elements in DESCENDING order: t = 1..r, c = R_desc[t-1]
    # R_desc[j] = R[r-1-j]
    T = p + q   # = p+q+2(t-1) with t-1 added so far
    for t in range(1, r+1):
        c = R[r-t]              # t-th largest
        # stats vs current D = P union {R[0..t-1] desc}, V = Q union {R[0..t-1] desc}
        aP, SPgt = gt_stats(P, preP, c)
        bQ, SQgt = gt_stats(Q, preQ, c)
        SQle = sumQ - SQgt
        m, _ = gt_stats(R, preR, c)     # count of R elements > c (all have index < t-1)
        # preR_top(m) = sum of m largest R elements
        preR_topm = sumR - preR[r-m]
        a = aP + m
        b = bQ + m
        delta = 2*s_a - sumP - SPgt + SQle - 2*preR_topm + c*(a + b - T - 1)
        cost += delta
        if cost < best: best = cost
        T += 2
    print(best)

main()
