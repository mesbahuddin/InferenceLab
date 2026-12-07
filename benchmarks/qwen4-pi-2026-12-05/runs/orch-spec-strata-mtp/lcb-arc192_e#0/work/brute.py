import sys
MOD = 998244353

def solve(W, H, L, R, D, U):
    # DP: f[x][y] = number of paths ending at (x,y) within blocks.
    # f = 0 on hole points; else 1 + f[x-1][y] + f[x][y-1]
    ans = 0
    prev = [0] * (H + 1)
    for x in range(W + 1):
        cur = [0] * (H + 1)
        for y in range(H + 1):
            if L <= x <= R and D <= y <= U:
                cur[y] = 0
            else:
                v = 1
                if x > 0:
                    v += prev[y]
                if y > 0:
                    v += cur[y - 1]
                cur[y] = v % MOD
        ans = (ans + sum(cur)) % MOD
        prev = cur
    return ans

if __name__ == "__main__":
    W, H, L, R, D, U = map(int, sys.stdin.read().split())
    print(solve(W, H, L, R, D, U))