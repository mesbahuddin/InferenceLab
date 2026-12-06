import random, bisect
from brute import brute

def sim_total(n, A, B, C, S):
    offs = sorted([(C[i], i) for i in range(n) if (A[i]==1 and B[i]==0) or i in S], reverse=True)
    ons = sorted([(C[i], i) for i in range(n) if (A[i]==0 and B[i]==1) or i in S])
    cur = list(A)
    total = 0
    for _, i in offs + ons:
        cur[i] ^= 1
        total += sum(cur[k]*C[k] for k in range(n))
    return total

def solve(n, A, B, C, return_all=False):
    D1 = [(C[i], i) for i in range(n) if A[i]==1 and B[i]==0]
    D0 = [(C[i], i) for i in range(n) if A[i]==0 and B[i]==1]
    K  = [(C[i], i) for i in range(n) if A[i]==1 and B[i]==1]
    p, q, k = len(D1), len(D0), len(K)
    D1.sort()              # ascending by key (C, i)
    D0.sort()
    K.sort(reverse=True)   # descending by key: largest C first, then largest index
    D1_keys = [x[0] for x in D1]
    preD1 = [0]*(p+1)
    for i,(c,_) in enumerate(D1): preD1[i+1] = preD1[i] + c
    D0_keys = [x[0] for x in D0]
    preD0 = [0]*(q+1)
    for i,(c,_) in enumerate(D0): preD0[i+1] = preD0[i] + c
    W_K = sum(c for c,_ in K)
    # Total(0): baseline S=empty
    # offs = D1 desc, ons = D0 asc, common ones all non-excursed (n=m=p+q)
    CA = sum(c*pi for pi,(c,_) in enumerate(reversed(D1)))  # D1 desc: position pi (0-indexed) -> n=pi
    # careful: D1 sorted asc; reversed -> desc. position (1-indexed) = idx+1, n = idx.
    CA = sum(c*idx for idx,(c,_) in enumerate(reversed(D1)))
    CB = sum(c*(q - j + 1) for j,(c,_) in enumerate(D0, 1))
    total0 = CA + CB + W_K*(p+q)
    totals = [total0]
    W_S = 0  # sum of C over current S
    cur_total = total0
    for r in range(1, k+1):
        cj, ij = K[r-1]
        keyj = (cj, ij)
        cntD1_gt = p - bisect.bisect_right(D1, keyj)
        pos = bisect.bisect_left(D1, keyj)
        sumD1_lt = preD1[pos]
        cntD0_lt = bisect.bisect_left(D0, keyj)
        sumD0_lt = preD0[cntD0_lt]
        delta = sumD1_lt + sumD0_lt + cj*(cntD1_gt - cntD0_lt - p + 1) + 2*(W_K - W_S - cj)
        cur_total += delta
        totals.append(cur_total)
        W_S += cj
    if return_all:
        return totals
    return min(totals)

if __name__ == "__main__":
    random.seed(21)
    mm = 0
    for trial in range(300):
        n = random.randint(1, 9)
        A = [random.randint(0, 1) for _ in range(n)]
        B = [random.randint(0, 1) for _ in range(n)]
        C = [random.randint(1, 4) for _ in range(n)]  # heavy ties
        b = brute(n, A, B, C)
        f = solve(n, A, B, C)
        if b != f:
            mm += 1
            if mm <= 8:
                print("MISMATCH", n, A, B, C, "brute:", b, "solve:", f)
    print("mismatches:", mm, "/ 300")