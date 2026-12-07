import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1 + n]
    B = data[1 + n:1 + 2 * n]
    C = list(map(int, data[1 + 2 * n:1 + 3 * n]))

    ZERO = b'0'
    P = []  # A=1 -> B=0 (must flip down once)
    Q = []  # A=0 -> B=1 (must flip up once)
    R = []  # A=1 -> B=1 (optionally flip down+up)
    for i in range(n):
        a = A[i]
        b = B[i]
        if a == b:
            if a != ZERO:
                R.append(i)
        else:
            if a == ZERO:
                Q.append(i)
            else:
                P.append(i)

    m = len(P)
    nn = len(Q)
    totalP = 0
    for i in P:
        totalP += C[i]
    totalQ = 0
    for i in Q:
        totalQ += C[i]
    totalR = 0
    for i in R:
        totalR += C[i]
    W_B = totalQ + totalR

    if not P and not Q and not R:
        print(0)
        return

    # ---- prefix arrays over global orders ----
    # down order: (-C, index)
    order_d = sorted(range(n), key=lambda i: (-C[i], i))
    pos_d = [0] * n
    pcnt = [0] * (n + 1)
    psum = [0] * (n + 1)
    pset = [False] * n
    for i in P:
        pset[i] = True
    for pos, i in enumerate(order_d):
        pos_d[i] = pos
        pcnt[pos + 1] = pcnt[pos] + (1 if pset[i] else 0)
        psum[pos + 1] = psum[pos] + (C[i] if pset[i] else 0)

    # up order: (C, index)
    order_u = sorted(range(n), key=lambda i: (C[i], i))
    pos_u = [0] * n
    qcnt = [0] * (n + 1)
    qsum = [0] * (n + 1)
    qset = [False] * n
    for i in Q:
        qset[i] = True
    for pos, i in enumerate(order_u):
        pos_u[i] = pos
        qcnt[pos + 1] = qcnt[pos] + (1 if qset[i] else 0)
        qsum[pos + 1] = qsum[pos] + (C[i] if qset[i] else 0)

    # ---- base cost (S = empty) ----
    T0 = m + nn
    cost = totalR * T0
    for j, i in enumerate(sorted(P, key=lambda i: -C[i]), 1):
        cost += C[i] * (j - 1)
    for u, i in enumerate(sorted(Q, key=lambda i: C[i]), 1):
        cost += C[i] * (nn - u + 1)
    best = cost

    # ---- iterate flipping R bits in descending C order ----
    Rs = sorted(R, key=lambda i: (-C[i], i))
    L = len(Rs)
    suff = [0] * (L + 1)
    for k in range(L - 1, -1, -1):
        suff[k] = suff[k + 1] + C[Rs[k]]

    k = 0
    while k < L:
        c = C[Rs[k]]
        k2 = k
        while k2 < L and C[Rs[k2]] == c:
            k2 += 1
        SR_gt = totalR - suff[k]  # sum of C over R bits with C > c
        for kk in range(k, k2):
            ii = Rs[kk]
            j = kk - k
            cntP_below = pcnt[pos_d[ii]]
            sumP_above = totalP - psum[pos_d[ii]]
            cntQ_below = qcnt[pos_u[ii]]
            sumQ_below = qsum[pos_u[ii]]
            sumQ_above = totalQ - sumQ_below
            h = cntQ_below + j
            sumU_before = sumQ_below + j * c
            sumU_after = sumQ_above + SR_gt
            g = cntP_below + kk
            delta = (2 * W_B + c * g + sumP_above
                     - c * (m + kk + h + 1) - sumU_before - 2 * sumU_after)
            cost += delta
            if cost < best:
                best = cost
        k = k2

    print(best)

main()