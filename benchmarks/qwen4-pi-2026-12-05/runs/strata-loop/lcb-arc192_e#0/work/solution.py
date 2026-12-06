import sys

MOD = 998244353


# ---------------------------------------------------------------- pure python
def solve_slow(W, H, L, R, D, U):
    """Reference implementation (used only if numpy is unavailable)."""
    N = W + H + 6
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    inv_fact = [1] * (N + 1)
    inv_fact[N] = pow(fact[N], MOD - 2, MOD)
    g = inv_fact[N]
    for i in range(N, 0, -1):
        g = g * i % MOD
        inv_fact[i - 1] = g

    def C(n, k):
        if k < 0 or k > n or n < 0:
            return 0
        return fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD

    # all monotone paths in the full rectangle
    total = (C(W + H + 4, H + 2) - (H + 3) - (W + 1) * (H + 2)) % MOD

    # paths touching the hole, split by (last cell before entering, entered cell)
    bad = 0
    if L >= 1:                       # entered from the west: (L-1,y) -> (L,y)
        s = 0
        for y in range(D, U + 1):
            s += (C(L + y + 1, L) - 1) * (C(W - L + H - y + 2, W - L + 1) - 1)
        bad += s % MOD
    if D >= 1:                       # entered from the south: (x,D-1) -> (x,D)
        s = 0
        for x in range(L, R + 1):
            s += (C(x + D + 1, D) - 1) * (C(W - x + H - D + 2, H - D + 1) - 1)
        bad += s % MOD
    # paths whose start is already inside the hole
    a1, a2 = W - R, W - L
    b1, b2 = H - U, H - D
    T1 = C(a2 + b2 + 4, b2 + 2) - C(a1 + b2 + 3, b2 + 2)
    T2 = C(a2 + b1 + 3, b1 + 1) - C(a1 + b1 + 2, b1 + 1)
    bad += T1 - T2 - (a2 - a1 + 1) * (b2 - b1 + 1)
    return (total - bad) % MOD


# ---------------------------------------------------------------- numpy version
def _prefix_prod_mod(a, mod):
    """Inclusive prefix products mod `mod` over int64 array a (vectorised fold)."""
    n = a.size
    rows = int(n ** 0.5) + 1
    cols = (n + rows - 1) // rows
    pad = rows * cols - n
    if pad:
        a = np.concatenate([a, np.ones(pad, dtype=np.int64)])
    b = a.reshape(rows, cols).astype(np.int64, copy=True)
    for j in range(1, cols):                      # prefix products inside rows
        b[:, j] = b[:, j] * b[:, j - 1] % mod
    cum = np.ones(rows, dtype=np.int64)           # product of all previous rows
    acc = 1
    tot = b[:, -1].tolist()
    lst = [1] * rows
    for r in range(1, rows):
        acc = acc * tot[r - 1] % mod
        lst[r] = acc
    b = b * np.array(lst, dtype=np.int64).reshape(rows, 1) % mod
    return b.ravel()[:n]


def solve_fast(W, H, L, R, D, U):
    global np
    import numpy as _np
    np = _np
    mod = MOD
    N = W + H + 6

    # fact[i] = i!
    base = np.arange(N + 1, dtype=np.int64)
    base[0] = 1
    fact = _prefix_prod_mod(base, mod)

    # inv_fact[i] = (i!)^-1 :  inv_fact[i] = inv_fact[N] * prod_{j=i+1}^{N} j
    rev = np.arange(N, -1, -1, dtype=np.int64)          # rev[k] = N - k
    Q = _prefix_prod_mod(rev, mod)                       # Q[k] = prod_{j=N-k}^{N} j
    inv_last = pow(int(fact[N]), mod - 2, mod)
    inv_fact = np.empty(N + 1, dtype=np.int64)
    inv_fact[:N] = inv_last * Q[N - 1::-1] % mod         # P[i] = Q[N-1-i]
    inv_fact[N] = inv_last

    # total number of monotone paths inside the full rectangle
    total = (int(fact[W + H + 4]) * int(inv_fact[H + 2]) % mod
             * int(inv_fact[W + 2]) % mod - (H + 3) - (W + 1) * (H + 2)) % mod

    bad = 0
    CH = 1 << 20

    if L >= 1:                                          # entered from the west
        ik, ek = int(inv_fact[L]), int(inv_fact[W - L + 1])
        m = U - D + 1
        for st in range(0, m, CH):
            en = min(st + CH, m)
            y = np.arange(D + st, D + en, dtype=np.int64)
            a1 = fact[L + y + 1] * ik % mod * inv_fact[y + 1] % mod - 1
            a1 %= mod
            a2 = fact[W - L + H - y + 2] * ek % mod * inv_fact[H - y + 1] % mod - 1
            a2 %= mod
            bad += int((a1 * a2 % mod).sum() % mod)
        bad %= mod

    if D >= 1:                                          # entered from the south
        ik, ek = int(inv_fact[D]), int(inv_fact[H - D + 1])
        m = R - L + 1
        for st in range(0, m, CH):
            en = min(st + CH, m)
            x = np.arange(L + st, L + en, dtype=np.int64)
            b1 = fact[x + D + 1] * ik % mod * inv_fact[x + 1] % mod - 1
            b1 %= mod
            b2 = fact[W - x + H - D + 2] * ek % mod * inv_fact[W - x + 1] % mod - 1
            b2 %= mod
            bad += int((b1 * b2 % mod).sum() % mod)
        bad %= mod

    # paths starting inside the hole
    a1_, a2_ = W - R, W - L
    b1_, b2_ = H - U, H - D

    def C(n, k):
        if k < 0 or k > n or n < 0:
            return 0
        return int(fact[n]) * int(inv_fact[k]) % mod * int(inv_fact[n - k]) % mod

    T1 = C(a2_ + b2_ + 4, b2_ + 2) - C(a1_ + b2_ + 3, b2_ + 2)
    T2 = C(a2_ + b1_ + 3, b1_ + 1) - C(a1_ + b1_ + 2, b1_ + 1)
    bad += T1 - T2 - (a2_ - a1_ + 1) * (b2_ - b1_ + 1)
    return (total - bad) % mod


def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = (int(x) for x in data[:6])
    try:
        import numpy  # noqa: F401
        ans = solve_fast(W, H, L, R, D, U)
    except ImportError:
        ans = solve_slow(W, H, L, R, D, U)
    sys.stdout.write(str(ans % MOD) + "\n")


if __name__ == "__main__":
    main()
