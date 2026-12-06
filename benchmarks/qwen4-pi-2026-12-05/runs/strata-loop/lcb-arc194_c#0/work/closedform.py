import random
from brute import brute

def family_cost(n, A, B, C, S):
    offs = sorted([(C[i], i) for i in range(n) if (A[i]==1 and B[i]==0) or i in S], reverse=True)
    ons = sorted([(C[i], i) for i in range(n) if (A[i]==0 and B[i]==1) or i in S])
    cur = list(A)
    total = 0
    for _, i in offs + ons:
        cur[i] ^= 1
        total += sum(cur[k]*C[k] for k in range(n))
    return total

def closed_form(n, A, B, C):
    """min over r of Total(r), S = r largest common ones; costs assumed distinct-ish; verify vs family"""
    D1 = sorted([C[i] for i in range(n) if A[i]==1 and B[i]==0], reverse=True)
    D0 = sorted([C[i] for i in range(n) if A[i]==0 and B[i]==1])
    K = sorted([C[i] for i in range(n) if A[i]==1 and B[i]==1], reverse=True)
    p, q, k = len(D1), len(D0), len(K)
    W_K = sum(K); W_B = sum(D0)
    CA = sum(a*(pi) for pi, a in enumerate(D1))          # sum a_pi*(pi-1), 0-indexed pi
    CB = sum(b*(q - j + 1) for j, b in enumerate(D0, 1)) # b_j*(q-j+1)
    # prefix sums for D1 (desc) and D0 (asc)
    import bisect
    A_asc = sorted(D1)  # for cntA(>x) and PreA_lt(x)
    preA = [0]*(len(A_asc)+1)
    for i, x in enumerate(A_asc): preA[i+1] = preA[i] + x
    B_asc = D0
    preB = [0]*(len(B_asc)+1)
    for i, x in enumerate(B_asc): preB[i+1] = preB[i] + x
    def cntA_gt(x):  # number of D1 costs > x
        return p - bisect.bisect_right(A_asc, x)
    def PreA_lt(x):  # sum of D1 costs < x
        return preA[bisect.bisect_left(A_asc, x)]
    def cntB_lt(x):  # number of D0 costs < x
        return bisect.bisect_left(B_asc, x)
    def PreB_le(x):  # sum of D0 costs <= x
        return preB[bisect.bisect_right(B_asc, x)]
    Const = CA + CB + W_K*(p+q)
    best = None
    Csum = 0
    Hsum = 0  # not needed directly
    for r in range(k+1):
        # Total(r) = Const + sum_{i<=r} h_i + 2r*W_K - (p+q)*Csum_r - 2r*Csum_r
        if r > 0:
            c = K[r-1]
            h = PreA_lt(c) + PreB_le(c) + c*(2*r - 1 + q) + c*cntA_gt(c) - c*cntB_lt(c)
            # accumulate
            if r == 1:
                H = h
            else:
                H += h
        if r == 0:
            H = 0
        total = Const + H + 2*r*W_K - (p+q)*Csum - 2*r*Csum
        if best is None or total < best:
            best = total
        if r < k:
            Csum += K[r]
    return best

random.seed(5)
mm = 0
for trial in range(300):
    n = random.randint(1, 9)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = list(range(1, n+1))  # distinct costs -> no tie issues
    random.shuffle(C)
    b = brute(n, A, B, C)
    f = closed_form(n, A, B, C)
    if b != f:
        mm += 1
        if mm <= 5:
            print("MISMATCH", n, A, B, C, "brute:", b, "closed:", f)
print("mismatches:", mm, "/ 300")