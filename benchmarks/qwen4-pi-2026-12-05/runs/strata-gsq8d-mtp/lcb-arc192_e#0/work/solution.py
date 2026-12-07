import sys

MOD = 998244353

def main():
    W, H, L, R, D, U = map(int, sys.stdin.buffer.read().split())

    # Factorials up to the largest binomial argument needed.
    N = W + H + 10
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    inv_fact = [1] * (N + 1)
    inv_fact[N] = pow(fact[N], MOD - 2, MOD)
    for i in range(N, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD

    fa = fact; ia = inv_fact

    def C(n, k):
        if k < 0 or n < 0 or k > n:
            return 0
        return fa[n] * ia[k] % MOD * ia[n - k] % MOD

    # F(x,y) = C(x+y+2, x+1) - 1 = number of monotone paths (in the full grid)
    # ending at (x,y), counting the trivial path.
    #
    # Sum of F over the whole rectangle [0..W]x[0..H] (hockey-stick closed form):
    def SumRect(X, Y):
        if X < 0 or Y < 0:
            return 0
        return (C(X + Y + 4, Y + 2) - (X + 1) * (Y + 1) - X - Y - 4) % MOD

    # Sum of F over the hole [L..R]x[D..U]:
    hole_sum = (C(R + U + 4, R + 2) - C(R + D + 3, R + 2)
                - C(L + U + 3, L + 1) + C(L + D + 2, L + 1)
                - (R - L + 1) * (U - D + 1)) % MOD

    # Flow correction: paths of the frame = (sum of F over blocks) minus flows
    # injected by the hole. Only the hole's right edge (x=R) and top edge (y=U)
    # inject flow, with "escape counts" A_R(y) (paths from (R+1,y)) and
    # A_U(x) (paths from (x,U+1)); cells with x>R or y>U are all blocks, so
    # those escape counts are simple binomials.
    S2 = 0
    for y in range(D, U + 1):
        fv = (C(R + y + 2, R + 1) - 1) % MOD
        av = (C(W - R + H - y + 1, H - y + 1) - 1) % MOD
        S2 = (S2 + fv * av) % MOD

    S3 = 0
    for x in range(L, R + 1):
        fv = (C(x + U + 2, x + 1) - 1) % MOD
        av = (C(W - x + H - U + 1, H - U) - 1) % MOD
        S3 = (S3 + fv * av) % MOD

    ans = (SumRect(W, H) - hole_sum - S2 - S3) % MOD
    print(ans)

main()