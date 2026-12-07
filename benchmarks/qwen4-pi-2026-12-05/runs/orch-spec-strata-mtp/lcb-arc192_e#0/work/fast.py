import sys
MOD = 998244353

def solve(W, H, L, R, D, U):
    # Number of paths = full-grid paths (start anywhere, monotone R/U moves,
    # end anywhere) minus those that contain at least one hole point.
    #
    # Full-grid paths ending at (a,b) from any start:
    #   f(a,b) = 1 + f(a-1,b) + f(a,b-1), f(0,0)=1  =>  f(a,b) = C(a+b+2, a+1) - 1.
    # Paths from a fixed start (a,b) to any point in [a..W]x[b..H]:
    #   G(dx,dy) = sum_{i<=dx, j<=dy} C(i+j,i) = C(dx+dy+2, dx+1) - 1  (same formula).
    #
    # Total full-grid paths:
    #   Total = sum_{x=0..W} sum_{y=0..H} [C(x+y+2, x+1) - 1]
    #         = C(W+H+4, H+2) - H - 3 - (W+1)(H+1).
    #
    # Paths touching the hole: decompose by first hole point p1 and its
    # predecessor (unique per path). Predecessor is either to the left
    # (L-1, y) with y in [D,U]  (needs L >= 1), or below (x, D-1) with
    # x in [L,R]  (needs D >= 1). Prefix automatically avoids the hole.
    #   S1 = sum_{y=D..U} f(L-1, y) * G(W-L, H-y)
    #   S2 = sum_{x=L..R} f(x, D-1) * G(R-x, H-D)
    # Answer = Total - S1 - S2.

    n = W + H + 6
    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD
    inv_fact = [1] * (n + 1)
    inv_fact[n] = pow(fact[n], MOD - 2, MOD)
    for i in range(n, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD

    def C(a, b):
        if b < 0 or b > a or a < 0:
            return 0
        return fact[a] * inv_fact[b] % MOD * inv_fact[a - b] % MOD

    Total = (C(W + H + 4, H + 2) - H - 3 - (W + 1) * (H + 1)) % MOD

    S1 = 0
    if L >= 1:
        for y in range(D, U + 1):
            f = (C(L + y + 1, L) - 1) % MOD
            g = (C(W - L + H - y + 2, W - L + 1) - 1) % MOD
            S1 = (S1 + f * g) % MOD

    S2 = 0
    if D >= 1:
        for x in range(L, R + 1):
            f = (C(x + D + 1, x + 1) - 1) % MOD
            g = (C(R - x + H - D + 2, R - x + 1) - 1) % MOD
            S2 = (S2 + f * g) % MOD

    return (Total - S1 - S2) % MOD

if __name__ == "__main__":
    W, H, L, R, D, U = map(int, sys.stdin.read().split())
    print(solve(W, H, L, R, D, U))