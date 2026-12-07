import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    B = data[1+n:1+2*n]
    C = data[1+2*n:1+3*n]

    d1 = []  # C of bits with A=1, B=0 (must flip 1->0)
    e0 = []  # C of bits with A=0, B=1 (must flip 0->1)
    u  = []  # C of bits with A=1, B=1 (may be "recycled": flip 1->0 early, back 0->1 late)
    for i in range(n):
        c = int(C[i])
        a = A[i]; b = B[i]
        if a == b'1':
            if b == b'0':
                d1.append(c)
            else:
                u.append(c)
        else:
            if b == b'1':
                e0.append(c)

    d1.sort()
    e0.sort()
    p = len(d1); q = len(e0)

    # prefix sums of sorted d1 and e0
    pd = [0]*(p+1)
    for i, v in enumerate(d1): pd[i+1] = pd[i] + v
    pe = [0]*(q+1)
    for i, v in enumerate(e0): pe[i+1] = pe[i] + v

    # base = Total(T = empty)
    # pool1 = d1 sorted desc: coeff j (0-indexed); pool2 = e0 sorted asc: coeff q - j
    base = 0
    for j in range(p):
        base += d1[p-1-j] * j
    for j in range(q):
        base += e0[j] * (q - j)
    S_U = sum(u)
    base += S_U * (p + q)

    # process u in descending order; delta formula for adding bit c as next recycled bit
    u.sort(reverse=True)
    ans = base
    cur = base
    S0 = S_U
    for c in u:
        ld = bisect_left(d1, c)
        le = bisect_left(e0, c)
        delta = 2*S0 + pd[ld] + pe[le] - c*(ld + le + 1)
        cur += delta
        S0 -= c
        if cur < ans:
            ans = cur

    print(ans)

main()