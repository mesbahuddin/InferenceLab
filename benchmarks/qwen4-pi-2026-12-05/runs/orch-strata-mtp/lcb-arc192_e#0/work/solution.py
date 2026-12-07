import sys

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data[:6])
    MOD = 998244353

    # Precompute factorials / inverse factorials up to N
    N = W + H + 10
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    ifact = [1] * (N + 1)
    inv = pow(fact[N], MOD - 2, MOD)
    ifact[N] = inv
    for i in range(N, 0, -1):
        inv = inv * i % MOD
        ifact[i - 1] = inv

    fl = fact
    il = ifact

    def C(n, k):
        if k < 0 or k > n or n < 0:
            return 0
        return fl[n] * il[k] % MOD * il[n - k] % MOD

    def Csum(b, a, r):
        # sum_{n=a..b} C(n, r) = C(b+1, r+1) - C(a, r+1)
        return C(b + 1, r + 1) - C(a, r + 1)

    area = (R - L + 1) * (U - D + 1)

    # ---- GOOD = all (s,e,path) in full grid with s,e outside hole ----
    # S(X,Y) = C(X+Y+2, X+1) - 1 ; T_all = sum_{s} S(W-sx, H-sy)
    T_all = C(W + H + 4, W + 2) - W - H - 4 - (W + 1) * (H + 1)

    # T_ehole = sum_{e in hole} (C(ex+ey+2, ex+1) - 1)
    # per column x: sum_{y=D..U} C(x+y+2, x+1) = C(x+U+3, U+1) - C(x+D+2, D+1)
    # then hockey-stick over x:
    T_ehole = (Csum(R + U + 3, L + U + 3, U + 1)
               - Csum(R + D + 2, L + D + 2, D)
               - area)

    # T_shole-like: sum over hole of C(Wx-x + Hy-y + 2, Wx-x + 1)
    def hole_S(Wx, Hy):
        return (Csum(Wx - L + Hy - D + 3, Wx - R + Hy - D + 3, Hy - D + 1)
                - Csum(Wx - L + Hy - U + 2, Wx - R + Hy - U + 2, Hy - U)
                - area)

    T_shole = hole_S(W, H)
    T_both = hole_S(R, U)

    GOOD = (T_all - T_ehole - T_shole + T_both) % MOD

    # ---- BAD = paths (s,e outside hole) touching the hole ----
    BAD = 0
    # Bottom entry edges: p=(x, D-1) -> q=(x, D), x in [L, R]
    if D >= 1:
        cD = il[D]
        c1 = il[H - D + 1]
        c2 = il[U - D + 1]
        base = W + H - D + 2      # h1 fact index: base - x
        base2 = R + U - D + 2     # h2 fact index: base2 - x
        tot = 0
        for fa, fr, ib, iw, fe, ie in zip(
                fl[L + D + 1: R + D + 2],          # fact[x+D+1]
                fl[base - R: base - L + 1][::-1],  # fact[base-x]
                il[L + 1: R + 2],                  # ifact[x+1]
                il[W - R + 1: W - L + 2][::-1],    # ifact[W-x+1]
                fl[base2 - R: base2 - L + 1][::-1],# fact[base2-x]
                il[1: R - L + 2][::-1]):           # ifact[R-x+1]
            g = fa * cD % MOD * ib % MOD - 1
            h = fr * c1 % MOD * iw % MOD - fe * c2 % MOD * ie % MOD
            tot += g * h
        BAD += tot % MOD

    # Left entry edges: p=(L-1, y) -> q=(L, y), y in [D, U]
    if L >= 1:
        cL = il[L]
        c3 = il[W - L + 1]
        c4 = il[R - L + 1]
        base = W + H - L + 2      # h1 fact index: base - y
        base2 = R + U - L + 2     # h2 fact index: base2 - y
        tot = 0
        for fa, fr, ib, iw, fe, ie in zip(
                fl[L + D + 1: L + U + 2],          # fact[L+y+1]
                fl[base - U: base - D + 1][::-1],  # fact[base-y]
                il[D + 1: U + 2],                  # ifact[y+1]
                il[H - U + 1: H - D + 2][::-1],    # ifact[H-y+1]
                fl[base2 - U: base2 - D + 1][::-1],# fact[base2-y]
                il[1: U - D + 2][::-1]):           # ifact[U-y+1]
            g = fa * cL % MOD * ib % MOD - 1
            h = fr * c3 % MOD * iw % MOD - fe * c4 % MOD * ie % MOD
            tot += g * h
        BAD += tot % MOD

    print((GOOD - BAD) % MOD)

main()