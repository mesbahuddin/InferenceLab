"""Count monotone (right/up) paths in a (W+1)x(H+1) grid with a rectangular
hole [L..R]x[D..U] removed.  Answer modulo 998244353.

Derivation
----------
Let g(x,y) = C(x+y+2, x+1) - 1 = number of monotone paths ending at (x,y)
inside a full rectangle (start anywhere with coordinates >= 0).
Let N(w,h) = C(w+h+2, w+1) - 1 = number of monotone paths that start in some
cell and end anywhere inside a (w+1)x(h+1) box.

Total number of monotone paths of the whole rectangle:
    T(W,H) = sum_{x<=W,y<=H} g(x,y) = C(W+H+4,W+2) - (W+H+4) - (W+1)(H+1)
(a double hockey-stick sum).

Every path of the full rectangle that is *not* valid touches the hole.
Classify such paths by their FIRST hole cell (p,q); it lies in column L or
row D, or the path simply starts inside the hole.  Hence
    answer = T(W,H) - P1 - P2 - P3
where
  P1 = sum_{p=L..R} sum_{q=D..U} N(W-p, H-q)      (paths starting in the hole)
  P2 = sum_{q=D..U} g(L-1,q) * N(W-L, H-q)        (first enter at column L)
  P3 = sum_{p=L..R} g(p,D-1) * N(W-p, H-D)        (first enter at row D)
(P2/P3 are empty when L=0 / D=0.)  All the "prefix" counts are exact because
a monotone path ending at column L-1 (resp. row D-1) can never reach the hole.

P1 is a double sum of binomials over a rectangle, evaluated in closed form
with two hockey-stick steps:
    P(X,Y) := sum_{u<=X, v<=Y} C(u+v+2, u+1) = C(X+Y+4, Y+2) - X - Y - 4
P2/P3 are single sums of length <= max(W,H) -> O(W+H) overall.
"""

import sys

MOD = 998244353


def solve_numpy(np, W, H, L, R, D, U):
    """Vectorised solution."""
    n_max = W + H + 5          # largest factorial index needed

    def cumprod_mod(a):
        # inclusive prefix products mod MOD (Hillis-Steele scan)
        a = a.copy()
        n = a.size
        d = 1
        while d < n:
            a[d:] = a[d:] * a[:-d] % MOD
            d <<= 1
        return a

    # ---- factorials -------------------------------------------------------
    idx = np.arange(n_max + 1, dtype=np.int64)
    fact = idx.copy()
    fact[0] = 1
    fact = cumprod_mod(fact)

    # suffix products: S[k] = n_max*(n_max-1)*...*(n_max-k+1), S[0] = 1
    rev = np.empty(n_max + 1, dtype=np.int64)
    rev[0] = 1
    rev[1:] = np.arange(n_max, 0, -1, dtype=np.int64)
    S = cumprod_mod(rev)
    del rev

    invf_top = pow(int(fact[n_max]), MOD - 2, MOD)
    inv_fact = invf_top * S[::-1] % MOD
    del S

    def binom(n, k):
        # scalar binomial
        if k < 0 or n < 0 or k > n:
            return 0
        return int(fact[n]) * int(inv_fact[k]) % MOD * int(inv_fact[n - k]) % MOD

    def g(x, y):
        # number of monotone paths ending at (x,y) inside a full rectangle
        # starting anywhere with coordinates >= 0  ->  C(x+y+2, x+1) - 1
        return (binom(x + y + 2, x + 1) - 1) % MOD

    def Nf(w, h):
        # number of monotone paths starting at a cell and ending anywhere in a
        # (w+1) x (h+1) box  ->  C(w+h+2, w+1) - 1
        return (binom(w + h + 2, w + 1) - 1) % MOD

    # ---- total number of paths of the whole rectangle --------------------
    total = (binom(W + H + 4, W + 2) - (W + H + 4) - (W + 1) * (H + 1)) % MOD

    # ---- part 1: paths starting inside the hole --------------------------
    # sum_{u=u0..u1} sum_{v=v0..v1} C(u+v+2, u+1)  via double hockey stick
    # P(X,Y) = sum_{u<=X, v<=Y} C(u+v+2, u+1) = C(X+Y+4, Y+2) - X - Y - 4
    u0, u1 = W - R, W - L
    v0, v1 = H - U, H - D

    def P(X, Y):
        if X < 0 or Y < 0:
            return 0
        return (binom(X + Y + 4, Y + 2) - X - Y - 4) % MOD

    part1 = (P(u1, v1) - P(u0 - 1, v1) - P(u1, v0 - 1) + P(u0 - 1, v0 - 1)
             - (u1 - u0 + 1) * (v1 - v0 + 1)) % MOD

    # ---- part 2: paths entering the hole from the left (column L) --------
    part2 = 0
    if L >= 1:
        q = np.arange(D, U + 1, dtype=np.int64)
        # g(L-1, q) = C(L+q+1, L) - 1
        a = fact[L + q + 1] * (int(inv_fact[L]) * int(inv_fact[1])) % MOD * inv_fact[q + 1] % MOD - 1
        # N(W-L, H-q) = C(W-L+H-q+2, W-L+1) - 1
        w = W - L
        b = fact[w + H - q + 2] * (int(inv_fact[w + 1]) * int(inv_fact[1])) % MOD * inv_fact[H - q + 1] % MOD - 1
        part2 = int((a % MOD * (b % MOD) % MOD).sum() % MOD)

    # ---- part 3: paths entering the hole from below (row D) --------------
    part3 = 0
    if D >= 1:
        p = np.arange(L, R + 1, dtype=np.int64)
        # g(p, D-1) = C(p+D+1, p+1) - 1
        a = fact[p + D + 1] * (int(inv_fact[1]) * int(inv_fact[D])) % MOD * inv_fact[p + 1] % MOD - 1
        # N(W-p, H-D) = C(W-p+H-D+2, W-p+1) - 1
        b = fact[W - p + H - D + 2] * inv_fact[W - p + 1] % MOD * int(inv_fact[H - D + 1]) % MOD - 1
        part3 = int((a % MOD * (b % MOD) % MOD).sum() % MOD)

    return (total - part1 - part2 - part3) % MOD


def solve_python(W, H, L, R, D, U):
    """Fallback pure python solution."""
    n_max = W + H + 5
    fact = [1] * (n_max + 1)
    f = 1
    for i in range(1, n_max + 1):
        f = f * i % MOD
        fact[i] = f
    inv_fact = [1] * (n_max + 1)
    inv_fact[n_max] = pow(f, MOD - 2, MOD)
    for i in range(n_max, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD

    def binom(n, k):
        if k < 0 or n < 0 or k > n:
            return 0
        return fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD

    def g(x, y):
        return (binom(x + y + 2, x + 1) - 1) % MOD

    def Nf(w, h):
        return (binom(w + h + 2, w + 1) - 1) % MOD

    total = (binom(W + H + 4, W + 2) - (W + H + 4) - (W + 1) * (H + 1)) % MOD

    u0, u1 = W - R, W - L
    v0, v1 = H - U, H - D

    def P(X, Y):
        if X < 0 or Y < 0:
            return 0
        return (binom(X + Y + 4, Y + 2) - X - Y - 4) % MOD

    part1 = (P(u1, v1) - P(u0 - 1, v1) - P(u1, v0 - 1) + P(u0 - 1, v0 - 1)
             - (u1 - u0 + 1) * (v1 - v0 + 1)) % MOD

    part2 = 0
    if L >= 1:
        w = W - L
        s = 0
        for q in range(D, U + 1):
            s += g(L - 1, q) * Nf(w, H - q)
        part2 = s % MOD

    part3 = 0
    if D >= 1:
        s = 0
        for p in range(L, R + 1):
            s += g(p, D - 1) * Nf(W - p, H - D)
        part3 = s % MOD

    return (total - part1 - part2 - part3) % MOD


def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = (int(x) for x in data[:6])
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        ans = solve_numpy(np, W, H, L, R, D, U)
    else:
        ans = solve_python(W, H, L, R, D, U)
    sys.stdout.write(str(ans % MOD) + "\n")


if __name__=="__main__": main()
