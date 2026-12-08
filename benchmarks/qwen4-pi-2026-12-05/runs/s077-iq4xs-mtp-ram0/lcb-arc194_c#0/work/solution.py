import sys

def solve(A, B, C):
    N = len(A)
    X = []  # A=1, B=0  (must be turned off)
    Y = []  # A=0, B=1  (must be turned on)
    S1 = [] # A=1, B=1  (may be toggled off early then on late)
    for i in range(N):
        if A[i] == 1 and B[i] == 0:
            X.append(i)
        elif A[i] == 0 and B[i] == 1:
            Y.append(i)
        elif A[i] == 1 and B[i] == 1:
            S1.append(i)
    # s0 (A=0,B=0) positions are never touched.

    p, q, s = len(X), len(Y), len(S1)
    Xsum = 0
    for i in X:
        Xsum += C[i]
    S1sum = 0
    for i in S1:
        S1sum += C[i]

    # s1 sorted by C descending; the optimal toggle set is a prefix of this order.
    order = sorted(S1, key=lambda i: -C[i])

    # Coordinate compression of C values over relevant indices.
    vals = sorted(set([C[i] for i in X] + [C[i] for i in Y] + [C[i] for i in S1]))
    m = len(vals)
    idx = {v: k + 1 for k, v in enumerate(vals)}

    # Fenwick trees (count + sum) for the descending merge (X U toggle) and the
    # ascending merge (Y U toggle).
    cnt_d = [0] * (m + 1)
    sum_d = [0] * (m + 1)
    cnt_a = [0] * (m + 1)
    sum_a = [0] * (m + 1)
    tot_d = 0
    tot_a = 0

    def bit_add(cnt, sm, i, v):
        while i <= m:
            cnt[i] += 1
            sm[i] += v
            i += i & -i

    def bit_qcnt(cnt, i):
        r = 0
        while i > 0:
            r += cnt[i]
            i -= i & -i
        return r

    def bit_qsum(sm, i):
        r = 0
        while i > 0:
            r += sm[i]
            i -= i & -i
        return r

    for i in X:
        bit_add(cnt_d, sum_d, idx[C[i]], C[i])
    tot_d += p
    for i in Y:
        bit_add(cnt_a, sum_a, idx[C[i]], C[i])
    tot_a += q

    Sd = 0
    for k, c in enumerate(sorted((C[i] for i in X), reverse=True)):
        Sd += c * (k + 1)
    Sa = 0
    for k, c in enumerate(sorted((C[i] for i in Y), reverse=True)):
        Sa += c * (k + 1)

    Zsum = 0
    T = p + q
    # Total(t) = (Sd - Xsum) + (Sa - Zsum) + T*(S1sum - Zsum)
    best = (Sd - Xsum) + Sa + T * S1sum

    for t in range(1, s + 1):
        z = C[order[t - 1]]
        zi = idx[z]

        le = bit_qcnt(cnt_d, zi)
        lt = bit_qcnt(cnt_d, zi - 1)
        G = tot_d - le
        E = le - lt
        Sl = bit_qsum(sum_d, zi - 1)
        Sd += z * (G + E + 1) + Sl
        bit_add(cnt_d, sum_d, zi, z)
        tot_d += 1

        le = bit_qcnt(cnt_a, zi)
        lt = bit_qcnt(cnt_a, zi - 1)
        G = tot_a - le
        E = le - lt
        Sl = bit_qsum(sum_a, zi - 1)
        Sa += z * (G + E + 1) + Sl
        bit_add(cnt_a, sum_a, zi, z)
        tot_a += 1

        Zsum += z
        T += 2
        tot = (Sd - Xsum) + (Sa - Zsum) + T * (S1sum - Zsum)
        if tot < best:
            best = tot

    return best

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    N = int(data[0])
    A = [int(x) for x in data[1:1 + N]]
    B = [int(x) for x in data[1 + N:1 + 2 * N]]
    C = [int(x) for x in data[1 + 2 * N:1 + 3 * N]]
    sys.stdout.write(str(solve(A, B, C)) + "\n")

if __name__ == "__main__":
    main()