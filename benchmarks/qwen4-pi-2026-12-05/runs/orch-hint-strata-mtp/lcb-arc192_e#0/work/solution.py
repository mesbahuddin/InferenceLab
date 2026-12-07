import sys

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data[:6])
    MOD = 998244353

    N = W + H + 6
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    invfact = [1] * (N + 1)
    invfact[N] = pow(fact[N], MOD - 2, MOD)
    iv = invfact[N]
    for i in range(N, 0, -1):
        iv = iv * i % MOD
        invfact[i - 1] = iv

    def C(n, k):
        if k < 0 or n < 0 or k > n:
            return 0
        return fact[n] * invfact[k] % MOD * invfact[n - k] % MOD

    # T = total number of walks (any start, any end) in the full bounding rectangle.
    # T = C(W+H+4, H+2) - (H+3) - (W+1) - (W+1)*(H+1)
    T = (C(W + H + 4, H + 2) - (H + 3) - (W + 1) - (W + 1) * (H + 1)) % MOD

    # M = walks in the full rectangle that visit >=1 hole cell [L,R]x[D,U].
    # Decompose by the first hole cell c: prefix walk ends at a predecessor p
    # of c that is outside the hole (only possible for c in row D or column L),
    # or c is the start.  Continuations from c are unconstrained: Cont(c).
    # Cont(c) = C((W-cx)+(H-cy)+2, W-cx+1) - 1

    # M1: sum of Cont(c) over all hole cells
    m1 = 0
    invH_D1 = invfact[H - D + 1]
    invH_U = invfact[H - U]
    for cx in range(L, R + 1):
        a = W - cx
        t = (fact[a + H - D + 3] * invH_D1 - fact[a + H - U + 2] * invH_U) % MOD
        m1 += t * invfact[a + 2] % MOD
    m1 = (m1 - (R - L + 1) * (U - D + 1)) % MOD

    # M2: column c=L, predecessor from the left (needs L>=1).
    # A(L-1,cy) = C((L-1)+cy+2, L) - 1  (walks anywhere -> (L-1,cy), hole avoided automatically)
    m2 = 0
    if L >= 1:
        b = W - L
        for cy in range(D, U + 1):
            cont = (fact[b + H - cy + 2] * invfact[b + 1] % MOD * invfact[H - cy + 1] - 1) % MOD
            A = (fact[L + cy + 1] * invfact[L] % MOD * invfact[cy + 1] - 1) % MOD
            m2 += cont * A
        m2 %= MOD

    # M3: row c=D, predecessor from below (needs D>=1).
    m3 = 0
    if D >= 1:
        invH_D = invfact[H - D + 1]
        invD = invfact[D]
        for cx in range(L, R + 1):
            cont = (fact[W - cx + H - D + 2] * invfact[W - cx + 1] % MOD * invH_D - 1) % MOD
            A = (fact[cx + D + 1] * invfact[cx + 1] % MOD * invD - 1) % MOD
            m3 += cont * A
        m3 %= MOD

    print((T - m1 - m2 - m3) % MOD)

main()