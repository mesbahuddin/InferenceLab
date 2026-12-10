import sys

MOD = 998244353

def main():
    W,H,L,R,D,U = map(int, sys.stdin.read().split())
    maxN = W + H + 5
    fact = [1]*(maxN+1)
    for i in range(1, maxN+1):
        fact[i] = fact[i-1]*i % MOD
    invfact = [1]*(maxN+1)
    invfact[maxN] = pow(fact[maxN], MOD-2, MOD)
    for i in range(maxN, 0, -1):
        invfact[i-1] = invfact[i]*i % MOD

    def C(n,k):
        if k < 0 or k > n or n < 0:
            return 0
        return fact[n]*invfact[k]%MOD*invfact[n-k]%MOD

    def Fval(x,y):
        if y < 0 or y > H or x < 0 or x > W: return 0
        ap = W-x; bp = H-y
        return (C(ap+bp+2, ap+1) - 1) % MOD

    def rect_sum(x1,x2,y1,y2):
        if x1 > x2 or y1 > y2: return 0
        a_lo = W - x2; a_hi = W - x1
        b_lo = H - y2; b_hi = H - y1
        res = (C(a_hi+b_hi+4, b_hi+2) - C(a_lo+b_hi+3, b_hi+2)
               - C(a_hi+b_lo+3, b_lo+1) + C(a_lo+b_lo+2, b_lo+1))
        res -= (x2-x1+1)*(y2-y1+1)
        return res % MOD

    total = 0

    # above band (y in [U+1, H])
    if U < H:
        total += rect_sum(0, W, U+1, H)

    # right-mid band (x in [R+1, W], y in [D, U])
    if R < W:
        total += rect_sum(R+1, W, D, U)

    # right-bottom band (x in [R+1, W], y in [0, D-1])
    if R < W and D > 0:
        total += rect_sum(R+1, W, 0, D-1)

    M = R - L
    N = U - D + 1

    # left strip
    if L > 0:
        # H(x) = F(x, U+1)
        Harr = [0]*L
        for x in range(L):
            Harr[x] = Fval(x, U+1) if U+1 <= H else 0
        # suffix sums of H
        SufH = [0]*(L+1)
        for x in range(L-1, -1, -1):
            SufH[x] = (SufH[x+1] + Harr[x]) % MOD

        # P1 = sum_{dx=0..L-1} (L-dx) C(dx+N+1, dx+2)
        P1 = 0
        for dx in range(L):
            P1 = (P1 + (L-dx)*C(dx+N+1, dx+2)) % MOD
        # P2 = sum_{dx=0..L-1} C(dx+N, dx+1) SufH[dx]
        P2 = 0
        for dx in range(L):
            P2 = (P2 + C(dx+N, dx+1)*SufH[dx]) % MOD
        leftmid = (P1 + P2) % MOD
        total += leftmid

        if D > 0:
            # LB1
            LB1 = 0
            for dx in range(L):
                LB1 = (LB1 + (L-dx)*C(dx+D+1, dx+2)) % MOD
            # A1
            A1 = 0
            for dx in range(L):
                A1 = (A1 + C(dx+D, dx+1)*C(L+N-dx+1, N+1)) % MOD
            # A2
            A2 = 0
            for dx in range(L):
                A2 = (A2 + C(dx+D, dx+1)*(L+1-dx)) % MOD
            # T4
            T4 = 0
            for x in range(L):
                T4 = (T4 + Harr[x]*C(D+N+x+1, x+1)) % MOD
            # T5
            T5 = 0
            for x in range(L):
                T5 = (T5 + Harr[x]*C(N+x+1, N)) % MOD
            LB2 = (A1 - A2 + T4 - T5) % MOD

            # LB3
            LB3 = 0
            # first part
            for yp in range(D):
                coef = (C(yp+L+1, yp+1) - 1) % MOD
                m = D - yp
                g = (C(m+M+1, m) - 1) % MOD
                LB3 = (LB3 + coef*g) % MOD
            # second part
            if R < W:
                for ypp in range(D):
                    Fw = Fval(R+1, ypp)
                    inner = (C(L+M+ypp+2, ypp+1) - C(M+ypp+2, M+1)) % MOD
                    LB3 = (LB3 + Fw*inner) % MOD
            total += (LB1 + LB2 + LB3) % MOD

    # middle-bottom band (x in [L,R], y in [0,D-1])
    if D > 0:
        # part1
        part1 = 0
        for dx in range(M+1):
            part1 = (part1 + (M+1-dx)*C(dx+D+1, dx+2)) % MOD
        # part2
        part2 = 0
        if R < W:
            for yp in range(D):
                Fw = Fval(R+1, yp)
                inner = (C(yp+M+2, yp+1) - 1) % MOD
                part2 = (part2 + Fw*inner) % MOD
        total += (part1 + part2) % MOD

    print(total % MOD)

if __name__ == "__main__":
    main()
