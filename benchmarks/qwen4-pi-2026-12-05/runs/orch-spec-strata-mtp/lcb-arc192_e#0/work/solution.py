import sys

MOD = 998244353

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data[:6])

    # Counting identities (mod MOD):
    #  f(a,b)   = C(a+b+2, a+1) - 1 : full-grid monotone paths ENDING at (a,b), any start
    #  G(dx,dy) = C(dx+dy+2, dx+1)-1: full-grid monotone paths STARTING at a fixed point,
    #            ending anywhere in a dx x dy box (same formula).
    # Answer = Total - S1 - S2 - S3:
    #  Total: all full-grid paths
    #  S1: paths first entering the hole through its left edge  (needs L>=1)
    #  S2: paths first entering the hole through its bottom edge (needs D>=1)
    #  S3: paths starting inside the hole.

    N = W + H + 6
    fact = [1] * (N + 1)
    f = 1
    for i in range(1, N + 1):
        f = f * i % MOD
        fact[i] = f
    inv_fact = [1] * (N + 1)
    inv_fact[N] = pow(fact[N], MOD - 2, MOD)
    iv = inv_fact[N]
    for i in range(N, 0, -1):
        iv = iv * i % MOD
        inv_fact[i - 1] = iv

    # modular inverses 1..N (linear recurrence)
    inv = [0] * (N + 1)
    if N >= 1:
        inv[1] = 1
    for i in range(2, N + 1):
        inv[i] = (MOD - (MOD // i) * inv[MOD % i]) % MOD

    def C(n, k):
        if k < 0 or k > n:
            return 0
        return fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD

    # Total = C(W+H+4, H+2) - W - H - 4 - (W+1)*(H+1)
    Total = (C(W + H + 4, H + 2) - W - H - 4 - (W + 1) * (H + 1)) % MOD

    # S3 = sum_{x=L..R} sum_{y=D..U} [C(W-x+H-y+2, W-x+1) - 1]
    #    = [C(b+d+4,d+2) - C(a+d+3,d+2)] - [C(b+c+2,c+1) - C(a+c+1,c+1)]
    #      - (b-a+1)*(d-c+1),  a=W-R, b=W-L, c=H-U, d=H-D.
    a = W - R; b = W - L; c = H - U; d = H - D
    S3 = (C(b + d + 4, d + 2) - C(a + d + 3, d + 2)
          - C(b + c + 3, c + 1) + C(a + c + 2, c + 1)
          - (b - a + 1) * (d - c + 1)) % MOD

    S1 = 0
    if L >= 1:
        # S1 = sum_{y=D..U} (C(L+y+1, L) - 1) * (C(W+H-L-y+2, W-L+1) - 1)
        # A(y) = C(L+y+1, L):        A(y+1) = A(y)*(L+y+2)*inv[y+2]
        # B(y) = C(W+H-L-y+2, W-L+1): B(y+1) = B(y)*(H-y+1)*inv[W+H-L-y+2]
        A = C(L + D + 1, L)
        B = C(W + H - L - D + 2, W - L + 1)
        s = 0
        y = D
        while y < U:
            s += (A - 1) * (B - 1)
            A = A * (L + y + 2) % MOD * inv[y + 2] % MOD
            B = B * (H - y + 1) % MOD * inv[W + H - L - y + 2] % MOD
            y += 1
        s += (A - 1) * (B - 1)
        S1 = s % MOD

    S2 = 0
    if D >= 1:
        # S2 = sum_{x=L..R} (C(x+D+1, D) - 1) * (C(W+H-D-x+2, H-D+1) - 1)
        # A(x) = C(x+D+1, D):         A(x+1) = A(x)*(x+D+2)*inv[x+2]
        # B(x) = C(W+H-D-x+2, H-D+1): B(x+1) = B(x)*(W-x+1)*inv[W+H-D-x+2]
        A = C(L + D + 1, D)
        B = C(W + H - D - L + 2, H - D + 1)
        s = 0
        x = L
        while x < R:
            s += (A - 1) * (B - 1)
            A = A * (x + D + 2) % MOD * inv[x + 2] % MOD
            B = B * (W - x + 1) % MOD * inv[W + H - D - x + 2] % MOD
            x += 1
        s += (A - 1) * (B - 1)
        S2 = s % MOD

    print((Total - S1 - S2 - S3) % MOD)

if __name__ == "__main__":
    main()