import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    L = [0] * N; R = [0] * N
    for i in range(N):
        L[i] = int(data[idx]); R[i] = int(data[idx + 1]); idx += 2
    Q = int(data[idx]); idx += 1

    MAXV = 500000
    bit = [0] * (MAXV + 2)

    def find_first(v):
        # smallest x in [1, MAXV] with x + c(x) >= v
        lo = 1
        hi = MAXV
        while lo < hi:
            mid = (lo + hi) >> 1
            # inline BIT prefix sum
            s = 0
            p = mid
            while p > 0:
                s += bit[p]
                p -= p & -p
            if mid + s >= v:
                hi = mid
            else:
                lo = mid + 1
        return lo

    def add(a, d, val):
        # range add val to [a, d] inclusive
        p = a
        while p <= MAXV:
            bit[p] += val
            p += p & -p
        p = d + 1
        if p <= MAXV:
            while p <= MAXV:
                bit[p] += -val
                p += p & -p

    for i in range(N):
        Li = L[i]; Ri = R[i]
        # f_max
        p = MAXV
        s = 0
        while p > 0:
            s += bit[p]
            p -= p & -p
        f_max = MAXV + s
        if f_max < Li:
            continue
        # f_min = 1 + c(1)
        c1 = 0
        p = 1
        while p > 0:
            c1 += bit[p]
            p -= p & -p
        f_min = 1 + c1
        if f_min > Ri:
            continue
        a = find_first(Li)
        if f_max >= Ri + 1:
            d = find_first(Ri + 1)
        else:
            d = MAXV + 1
        if a < d:
            add(a, d - 1, 1)

    out = []
    app = out.append
    for _ in range(Q):
        x = int(data[idx]); idx += 1
        s = 0
        p = x
        while p > 0:
            s += bit[p]
            p -= p & -p
        app(str(x + s))
    sys.stdout.write('\n'.join(out) + '\n')

main()
