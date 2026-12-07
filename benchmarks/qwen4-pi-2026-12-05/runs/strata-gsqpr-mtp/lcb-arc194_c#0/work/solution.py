import sys

def solve(N, A, B, C):
    E10 = []  # 1->0
    E01 = []  # 0->1
    E11 = []  # 1->1 (flip twice candidates)
    for i in range(N):
        a, b, c = A[i], B[i], C[i]
        if a == b:
            if a == 1: E11.append(c)
        elif a == 1: E10.append(c)
        else: E01.append(c)

    vals = sorted(set(E10 + E01 + E11))
    idx = {v: i + 1 for i, v in enumerate(vals)}
    M = len(vals)

    # Fenwick trees for counts and sums
    class BIT:
        def __init__(self):
            self.cnt = [0]*(M+1)
            self.sm = [0]*(M+1)
        def add(self, i, v):
            while i <= M:
                self.cnt[i] += 1
                self.sm[i] += v
                i += i & -i
        def pref(self, i):  # count & sum for indices <= i
            c = s = 0
            while i > 0:
                c += self.cnt[i]; s += self.sm[i]
                i -= i & -i
            return c, s

    biI = BIT(); biD = BIT()
    for c in E10: biI.add(idx[c], c)
    for c in E01: biD.add(idx[c], c)

    # base cost k=0: I = E10 desc, D = E01 asc, all E11 untouched
    Idesc = sorted(E10, reverse=True)
    fI = sum(i*c for i, c in enumerate(Idesc))
    ascd = sorted(E01)
    fD = sum((len(ascd)-i)*c for i, c in enumerate(ascd))
    p, q, r = len(E10), len(E01), len(E11)
    E11desc = sorted(E11, reverse=True)
    suffix = [0]*(r+1)
    for i in range(r-1, -1, -1):
        suffix[i] = suffix[i+1] + E11desc[i]
    cost = fI + fD + (p+q)*suffix[0]
    best = cost

    for k in range(1, r+1):
        c = E11desc[k-1]
        pos = idx[c]
        # I: cnt_ge = |I| - count(<c); sum_lt
        cntI_lt, sumI_lt = biI.pref(pos-1) if pos > 1 else (0, 0)
        cntI_ge = (p + (k-1)) - cntI_lt
        # D: cnt_gt = |D| - count(<=c); sum_lt
        cntD_le, sumD_lt = biD.pref(pos)
        cntD_gt = (q + (k-1)) - cntD_le
        dI = c*cntI_ge + sumI_lt
        dD = c*(cntD_gt + 1) + sumD_lt
        m = p + q + 2*(k-1)
        delta = dI + dD + 2*suffix[k] - m*c
        cost += delta
        if cost < best: best = cost
        biI.add(pos, c); biD.add(pos, c)

    return best

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    B = list(map(int, data[1+n:1+2*n]))
    C = list(map(int, data[1+2*n:1+3*n]))
    print(solve(n, A, B, C))

if __name__ == '__main__':
    main()
