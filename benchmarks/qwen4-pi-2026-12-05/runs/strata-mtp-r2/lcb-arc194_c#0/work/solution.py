import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    B = data[1+n:1+2*n]
    C = list(map(int, data[1+2*n:1+3*n]))

    D1 = []  # A=1, B=0 : flipped 1->0, cost C*(slot-1), early slots good
    D2 = []  # A=0, B=1 : flipped 0->1, cost C*(T-slot+1), late slots good
    E1 = []  # A=1, B=1 : either stay on (cost C*T) or windowed (cost C*(T-wl))
    for i in range(n):
        a = A[i]; b = B[i]
        if a == b:
            if a == b'1':
                E1.append(C[i])
        else:
            if a == b'1':
                D1.append(C[i])
            else:
                D2.append(C[i])

    m1 = len(D1); m2 = len(D2); k = len(E1)
    m = m1 + m2
    S_E1 = sum(E1)

    # cost(0): no windows. T = m.
    # D1 sorted desc get slots 1..m1 (cost v*(rank-1)); D2 sorted asc get slots m1+1..m (mult m2-rank+1)
    T0 = m
    cost0 = 0
    for r, v in enumerate(sorted(D1, reverse=True), 1):
        cost0 += v * (r - 1)
    for r, v in enumerate(sorted(D2), 1):
        cost0 += v * (m2 - r + 1)
    cost0 += S_E1 * T0

    if k == 0:
        print(cost0)
        return

    # Marginal analysis: windowing the p-th largest E1 value u_p adds
    # Δ(p) = 2*S_E1 + sum_{D1 < u_p} + sum_{D2 < u_p} - 2*U_{p-1} - u_p * wl_p
    # wl_p = m1 + 1 + #{D2 < u_p} - #{D1 >= u_p}
    d1s = sorted(D1)
    d2s = sorted(D2)
    # prefix sums
    ps1 = [0]*(m1+1)
    for i, v in enumerate(d1s): ps1[i+1] = ps1[i] + v
    ps2 = [0]*(m2+1)
    for i, v in enumerate(d2s): ps2[i+1] = ps2[i] + v

    u = sorted(E1, reverse=True)
    best = cost0
    cur = cost0
    Uprev = 0
    for p in range(1, k+1):
        e = u[p-1]
        # sum of D1 values < e, count of D1 >= e
        i1 = bisect_left(d1s, e)          # first index with d1s[idx] >= e
        sumD1_lt = ps1[i1]
        n1_ge = m1 - i1
        i2 = bisect_left(d2s, e)          # first index with d2s[idx] >= e
        sumD2_lt = ps2[i2]
        n2_lt = i2
        wl = m1 + 1 + n2_lt - n1_ge
        cur += 2*S_E1 + sumD1_lt + sumD2_lt - 2*Uprev - e*wl
        Uprev += e
        if cur < best:
            best = cur
    print(best)

main()