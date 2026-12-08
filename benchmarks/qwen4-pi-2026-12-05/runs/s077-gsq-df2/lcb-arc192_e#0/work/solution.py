import sys
from array import array

MOD = 998244353


def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = (int(t) for t in data[:6])

    N = W + H + 10
    fact = array('q', bytes(8 * (N + 1)))
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    invf = array('q', bytes(8 * (N + 1)))
    invf[N] = pow(f, MOD - 2, MOD)
    for i in range(N, 0, -1):
        invf[i - 1] = invf[i] * i % MOD

    def P(w, h):
        """Number of monotone (+x/+y) paths contained in a (w x h) grid of cells."""
        if w <= 0 or h <= 0:
            return 0
        return (fact[w + h + 2] * invf[w + 1] % MOD * invf[h + 1] % MOD
                - w * h - w - h - 2) % MOD

    # --- Route "R": every such path lives in  [0,W]x[0,D-1]  u  [R+1,W]x[D,H] ---
    NR = P(W + 1, D) + P(W - R, H - D + 1)
    if D >= 1 and R < W:
        iD = invf[D]
        iH = invf[H - D + 1]
        s = 0
        for x in range(R + 1, W + 1):
            a = fact[x + D + 1] * invf[x + 1] % MOD * iD % MOD - 1
            b = fact[W - x + H - D + 2] * invf[W - x + 1] % MOD * iH % MOD - 1
            s = (s + a * b) % MOD
        NR = (NR + s) % MOD

    # --- Route "L": every such path lives in  [0,L-1]x[0,H]  u  [L,W]x[U+1,H] ---
    NL = P(L, H + 1) + P(W - L + 1, H - U)
    if U < H and L >= 1:
        iL = invf[L]
        iW = invf[W - L + 1]
        s = 0
        for y in range(U + 1, H + 1):
            a = fact[L + y + 1] * invf[y + 1] % MOD * iL % MOD - 1
            b = fact[W - L + H - y + 2] * iW % MOD * invf[H - y + 1] % MOD - 1
            s = (s + a * b) % MOD
        NL = (NL + s) % MOD

    ans = (NR + NL - P(L, D) - P(W - R, H - U)) % MOD
    sys.stdout.write(str(ans) + "\n")


main()