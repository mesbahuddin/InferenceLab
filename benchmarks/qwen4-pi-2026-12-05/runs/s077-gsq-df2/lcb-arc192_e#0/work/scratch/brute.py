import sys
sys.setrecursionlimit(10000)

def solve_brute(W,H,L,R,D,U):
    MOD = 998244353
    # F(x,y) = number of monotone paths starting at (x,y) staying in region
    def block(x,y):
        return (x<L) or (x>R) or (y<D) or (y>U)
    F = [[0]*(H+2) for _ in range(W+2)]
    tot = 0
    for x in range(W,-1,-1):
        for y in range(H,-1,-1):
            if not block(x,y):
                continue
            v = 1
            if x+1 <= W and block(x+1,y):
                v += F[x+1][y]
            if y+1 <= H and block(x,y+1):
                v += F[x][y+1]
            F[x][y] = v % MOD
            tot = (tot + v) % MOD
    return tot

# number of monotone paths in the FULL grid (start anywhere) = sum over all cells Q
def t_full(W,H,MOD=998244353):
    Q = [[0]*(H+2) for _ in range(W+2)]
    tot = 0
    for x in range(W,-1,-1):
        for y in range(H,-1,-1):
            v = 1
            if x+1 <= W: v += Q[x+1][y]
            if y+1 <= H: v += Q[x][y+1]
            Q[x][y] = v % MOD
            tot = (tot+v) % MOD
    return tot, Q

def t_full_formula(W,H,MOD=998244353):
    # T_full = C(W+H+4, W+2) - W - H - 4 - (W+1)(H+1)
    from math import comb
    return (comb(W+H+4,W+2) - W - H - 4 - (W+1)*(H+1)) % MOD

def q_formula(x,y,W,H,MOD=998244353):
    from math import comb
    a = W-x; b = H-y
    return (comb(a+b+2,a+1)-1) % MOD

if __name__ == "__main__":
    W,H,L,R,D,U = map(int, sys.argv[1:7])
    print("brute region:", solve_brute(W,H,L,R,D,U))
    tf, Q = t_full(W,H)
    print("t_full brute:", tf, " formula:", t_full_formula(W,H))
    # check Q formula
    bad_q = [(x,y) for x in range(W+1) for y in range(H+1) if Q[x][y] != q_formula(x,y,W,H)]
    print("Q mismatches:", bad_q[:5])
    print("T_full - brute_region =", (tf - solve_brute(W,H,L,R,D,U)) % 998244353)