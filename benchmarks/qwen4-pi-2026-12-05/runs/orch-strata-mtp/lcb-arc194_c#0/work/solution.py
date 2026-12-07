import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1 + n]
    B = data[1 + n:1 + 2 * n]
    C = data[1 + 2 * n:1 + 3 * n]

    # Classify indices:
    #   D: A=1,B=0 -> must turn off   (set O)
    #   U: A=0,B=1 -> must turn on    (set P)
    #   K: A=1,B=1 -> optionally toggle off and back on (optimal choice: a
    #        prefix of K sorted by C descending joins O and P simultaneously)
    D = []; U = []; K = []
    da = D.append; ua = U.append; ka = K.append
    one = b'1'
    for a, b, c in zip(A, B, C):
        if a == one:
            if b == one:
                ka(int(c))
            else:
                da(int(c))
        elif b == one:
            ua(int(c))

    m = len(D); p = len(U)
    D.sort(); U.sort()  # ascending; bisect-ready

    # prefix sums of D and U (ascending)
    prefD = [0] * (m + 1)
    for i, v in enumerate(D):
        prefD[i + 1] = prefD[i] + v
    prefU = [0] * (p + 1)
    for i, v in enumerate(U):
        prefU[i + 1] = prefU[i] + v

    # Initial totals for S empty:
    # O = D in decreasing C order: offInner = sum o_j*(j-1)  (1-indexed j)
    offInner = 0
    for i in range(m):
        offInner += D[i] * (m - 1 - i)
    # P = U in increasing C order: onInner = sum n_j*(p-j+1)
    onInner = 0
    for i in range(p):
        onInner += U[i] * (p - i)
    F = 0
    for v in K:
        F += v

    ans = offInner + onInner + (m + p) * F

    # Add K elements one by one in descending order (S grows as a prefix).
    # Since every element already in S is >= the current x, the Fenwick-tree
    # maintenance for O and P degenerates to static queries over D and U:
    #   offInner += x*(cnt_D_ge(x) + |S|) + sum_D_lt(x)
    #   onInner  += x*(cnt_U_ge(x) + |S| + 1) + sum_U_lt(x)
    s = 0
    for x in sorted(K, reverse=True):
        iD = bisect_left(D, x)
        offInner += x * (m - iD + s) + prefD[iD]
        iU = bisect_left(U, x)
        onInner += x * (p - iU + s + 1) + prefU[iU]
        s += 1
        F -= x
        cand = offInner + onInner + (m + s + p + s) * F
        if cand < ans:
            ans = cand

    sys.stdout.write(str(ans) + "\n")

main()