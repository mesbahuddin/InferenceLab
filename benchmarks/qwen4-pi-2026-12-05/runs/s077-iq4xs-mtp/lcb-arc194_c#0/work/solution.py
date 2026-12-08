import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    B = data[1+n:1+2*n]
    C = list(map(int, data[1+2*n:1+3*n]))

    ONE = b'1'
    down = []  # A=1,B=0 : "left" flips
    up = []    # A=0,B=1 : "right" flips
    E = []     # A=B=1   : may be flipped twice (drop early, restore late)
    for i in range(n):
        if A[i] == B[i]:
            if A[i] == ONE:
                E.append(C[i])
        elif A[i] == ONE:
            down.append(C[i])
        else:
            up.append(C[i])

    d = len(down)
    u = len(up)
    if d + u == 0:
        print(0)
        return

    # Cost model (proven optimal structure):
    #  total cost = Lcost + Rcost + U*F where
    #  L = down + chosen-E, sorted desc, factors 0,1,2,...
    #    (Lcost = sum over unordered pairs of min)
    #  R = up + chosen-E, sorted asc, factors R, R-1,...,1
    #    (Rcost = sum over unordered pairs of min  +  sum of R elements)
    #  U = sum of C over unflipped E bits, F = total number of ops = d+u+2*|S|
    # Optimal S is a threshold set: the r largest E values, for some r.

    def pair_min_cost(arr):
        arr.sort()
        R = len(arr)
        return sum((R - 1 - k) * v for k, v in enumerate(arr))

    Lcost = pair_min_cost(down)
    Rcost = pair_min_cost(up) + sum(up)
    U = sum(E)
    F = d + u
    best = Lcost + Rcost + U * F

    # coordinate compression for Fenwick trees over L and R multisets
    vals = sorted(set(C))
    comp = {v: i + 1 for i, v in enumerate(vals)}
    M = len(vals)
    cntL = [0] * (M + 1); smL = [0] * (M + 1)
    cntR = [0] * (M + 1); smR = [0] * (M + 1)
    nL = 0; nR = 0

    def add(cnt, sm, i, v):
        while i <= M:
            cnt[i] += 1
            sm[i] += v
            i += i & (-i)

    def query(cnt, sm, i):
        c = 0; s = 0
        while i > 0:
            c += cnt[i]
            s += sm[i]
            i -= i & (-i)
        return c, s

    for v in down:
        add(cntL, smL, comp[v], v)
    for v in up:
        add(cntR, smR, comp[v], v)
    nL = d; nR = u

    E.sort(reverse=True)
    for c in E:
        i = comp[c]
        cl, sl = query(cntL, smL, i)   # elements <= c in L
        cr, sr = query(cntR, smR, i)   # elements <= c in R
        # delta of Lcost: adding c pairs with every existing x, contributing min(c,x)
        dL = sl + c * (nL - cl)
        # delta of Rcost: new pairs contribute min(c,y), plus c's own +1 factor
        dR = sr + c * (nR - cr) + c
        add(cntL, smL, i, c)
        add(cntR, smR, i, c)
        nL += 1; nR += 1
        Lcost += dL
        Rcost += dR
        U -= c
        F += 2
        cur = Lcost + Rcost + U * F
        if cur < best:
            best = cur
    print(best)

main()