import sys

def solve():
    MOD = 998244353
    data = sys.stdin.read().split()
    W, H, L, R, D, U = int(data[0]), int(data[1]), int(data[2]), int(data[3]), int(data[4]), int(data[5])
    
    # Precompute factorials
    maxn = W + H + 10
    fact = [1] * (maxn + 1)
    for i in range(1, maxn + 1):
        fact[i] = fact[i-1] * i % MOD
    inv_fact = [1] * (maxn + 1)
    inv_fact[maxn] = pow(fact[maxn], MOD - 2, MOD)
    for i in range(maxn - 1, -1, -1):
        inv_fact[i] = inv_fact[i+1] * (i+1) % MOD
    
    def C(n, k):
        if k < 0 or k > n or n < 0:
            return 0
        return fact[n] * inv_fact[k] % MOD * inv_fact[n-k] % MOD
    
    def f_full(a, b):
        """Number of paths ending at (a,b) in full grid"""
        return (C(a + b + 2, a + 1) - 1 + MOD) % MOD
    
    def cont(a, b):
        """Number of paths from (a,b) to any endpoint in full grid"""
        return (C((W-a) + (H-b) + 2, W-a+1) - 1 + MOD) % MOD
    
    # Total paths in full grid (no hole)
    # = C(W+H+4, H+2) - (W+1)*(H+2) - H - 3
    Total = (C(W+H+4, H+2) - (W+1) * (H+2) - H - 3) % MOD
    
    # Bad paths: paths visiting at least one hole point [L,R]x[D,U]
    # Decomposed by first entry into the hole:
    # S1: enter from left at (L,y) for D<=y<=U, coming from (L-1,y)
    # S2: enter from below at (x,D) for L<=x<=R, coming from (x,D-1)  
    # S3: paths starting directly in the hole
    
    # S1
    S1 = 0
    if L >= 1:
        for y in range(D, U+1):
            S1 = (S1 + f_full(L-1, y) * cont(L, y)) % MOD
    
    # S2
    S2 = 0
    if D >= 1:
        for x in range(L, R+1):
            S2 = (S2 + f_full(x, D-1) * cont(x, D)) % MOD
    
    # S3: sum_{x=L}^{R} sum_{y=D}^{U} cont(x,y)
    # Using hockey-stick: for each x, inner sum over y simplifies to
    # C(W-x+H-D+3, W-x+2) - C(W-x+H-U+2, W-x+2) - (U-D+1)
    S3 = 0
    num_hole_rows = U - D + 1
    for x in range(L, R+1):
        m = W - x
        inner = (C(m + H - D + 3, m + 2) - C(m + H - U + 2, m + 2) - num_hole_rows) % MOD
        S3 = (S3 + inner) % MOD
    
    Bad = (S1 + S2 + S3) % MOD
    ans = (Total - Bad + MOD) % MOD
    print(ans)

solve()