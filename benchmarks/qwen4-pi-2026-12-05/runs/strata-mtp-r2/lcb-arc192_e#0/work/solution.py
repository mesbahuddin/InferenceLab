import sys

def main():
    data = sys.stdin.read().split()
    W, H, L, R, D, U = map(int, data[:6])
    MOD = 998244353

    N = W + H + 5
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    invfact = [1] * (N + 1)
    invfact[N] = pow(fact[N], MOD - 2, MOD)
    for i in range(N, 0, -1):
        invfact[i - 1] = invfact[i] * i % MOD

    def C(n, k):
        return fact[n] * invfact[k] % MOD * invfact[n - k] % MOD

    # Total paths in the full (W+1)x(H+1) grid (start anywhere):
    # f(x,y) = C(x+y+2, x+1) - 1  =>  F = C(W+H+4, H+2) - (H+3) - (W+1)*(H+2)
    F = (C(W + H + 4, H + 2) - (H + 3) - (W + 1) * (H + 2)) % MOD

    # Paths that touch the hole [L..R]x[D..U], split by first hole cell e.
    # For each such e, continuation from e is any monotone path in the full grid:
    #   S(x,y) = C((W-x)+(H-y)+2, W-x+1) - 1
    # e may be:
    #  (a) the start cell itself (path begins inside the hole): closed form below.
    #  (b) entered from below at (x, D), x in [L..R], prefix ends at (x, D-1):
    #      prefix count = C(x+D+1, x+1) - 1   (needs D >= 1)
    #  (c) entered from the left at (L, y), y in [D..U], prefix ends at (L-1, y):
    #      prefix count = C(L+y+1, L) - 1     (needs L >= 1)

    # (a) sum of S(x,y) over all hole cells, via
    #     sum_{a=A0..A1} sum_{b=B0..B1} C(a+b+2, a+1)
    # with a = W-x in [W-R, W-L], b = H-y in [H-U, H-D].
    def FF(A, B):
        # sum_{a=0..A} sum_{b=0..B} C(a+b+2, a+1), 0 if A<0 or B<0
        if A < 0 or B < 0:
            return 0
        return (C(A + B + 4, B + 2) - A - B - 4) % MOD

    A1, B1 = W - L, H - D
    A0, B0 = W - R - 1, H - U - 1
    startterm = (FF(A1, B1) - FF(A0, B1) - FF(A1, B0) + FF(A0, B0)
                 - (R - L + 1) * (U - D + 1)) % MOD

    sub = startterm
    if D >= 1:
        for x in range(L, R + 1):
            a = C(x + D + 1, x + 1) - 1
            s = C((W - x) + (H - D) + 2, W - x + 1) - 1
            sub += a * s
        sub %= MOD
    if L >= 1:
        for y in range(D, U + 1):
            a = C(L + y + 1, L) - 1
            s = C((W - L) + (H - y) + 2, W - L + 1) - 1
            sub += a * s
        sub %= MOD

    print((F - sub) % MOD)

main()