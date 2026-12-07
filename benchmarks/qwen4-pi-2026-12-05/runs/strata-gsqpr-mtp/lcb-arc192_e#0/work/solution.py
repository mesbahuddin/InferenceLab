import sys

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data)
    MOD = 998244353
    a = R - L          # middle width - 1
    b = L - 1          # left strip width - 1 (valid if L >= 1)
    wr = W - R - 1     # right strip width - 1 (valid if R < W)

    # every binomial top used below is <= W+H+3, so this table size is safe
    N = W + H + 10
    fact = [1] * N
    f = 1
    for i in range(1, N):
        f = f * i % MOD
        fact[i] = f
    invf = [1] * N
    iv = pow(fact[N-1], MOD-2, MOD)
    invf[N-1] = iv
    for i in range(N-1, 0, -1):
        iv = iv * i % MOD
        invf[i-1] = iv

    fa = fact
    ivf = invf
    M = MOD

    ans = 0

    def RectSum(n, m):
        # paths starting anywhere in an (n+1)x(m+1) full rectangle
        return (fa[n+m+4] * ivf[n+2] % M * ivf[m+2] % M - (n+2)*(m+2) - 1) % M

    # 1. right strip static
    if wr >= 0:
        ans += RectSum(wr, H)
    # 2. left strip static
    if b >= 0:
        ans += RectSum(b, H)
    # 3. middle static (both bands)
    if D >= 1:
        ans += RectSum(a, D-1)
    if U < H:
        ans += RectSum(a, H-U-1)

    bands = []
    if D >= 1:
        bands.append((0, D-1))
    if U < H:
        bands.append((U+1, H))

    iv_a1 = ivf[a+1]
    iv_wr1 = ivf[wr+1] if wr >= 0 else 0
    iv_b1 = ivf[b+1] if b >= 0 else 0

    # 4. middle -> right transitions: sum_k E(k)*(Psi(a,k,lo)-1)
    if wr >= 0:
        for lo, top in bands:
            for k in range(lo, top+1):
                E = fa[wr+H-k+2] * iv_wr1 % M * ivf[H-k+1] % M - 1
                psi = fa[a+k-lo+2] * iv_a1 % M * ivf[k-lo+1] % M - 1
                ans += E * psi
    # 5a. left -> middle static: sum_k Lambda(k)*P(a, top-k)
    if b >= 0:
        for lo, top in bands:
            for k in range(lo, top+1):
                lam = fa[b+k+2] * iv_b1 % M * ivf[k+1] % M - 1
                p = fa[a+top-k+2] * iv_a1 % M * ivf[top-k+1] % M - 1
                ans += lam * p
    # 5b. left -> middle -> right
    if b >= 0 and wr >= 0:
        iv_ab2 = ivf[a+b+2]
        iv_awr2 = ivf[a+wr+2]
        # lower band [0, D-1]: swapped summation order
        for j in range(0, D):
            E = fa[wr+H-j+2] * iv_wr1 % M * ivf[H-j+1] % M - 1
            inner = fa[a+b+j+3] * ivf[j+1] % M * iv_ab2 % M - fa[a+j+2] * iv_a1 % M * ivf[j+1] % M
            ans += E * inner
        # upper band [U+1, H]: closed form for Tmid
        for k in range(U+1, H+1):
            n = H - k
            lam = fa[b+k+2] * iv_b1 % M * ivf[k+1] % M - 1
            tmid = fa[a+wr+n+3] * iv_awr2 % M * ivf[n+1] % M - fa[a+n+2] * iv_a1 % M * ivf[n+1] % M
            ans += lam * tmid

    print(ans % M)

main()