import sys

def brute(W, H, L, R, D, U):
    MOD = 998244353
    # f[x][y] = number of paths starting at (x,y); process y desc, x desc
    # use rolling arrays over x
    # block(x,y): 0<=x<=W, 0<=y<=H, not (L<=x<=R and D<=y<=U)
    def blk(x, y):
        return not (L <= x <= R and D <= y <= U)
    cur = [0] * (W + 2)   # f for row y+1
    total = 0
    for y in range(H, -1, -1):
        nxt = [0] * (W + 2)
        for x in range(W, -1, -1):
            if blk(x, y):
                v = 1
                if x + 1 <= W and blk(x + 1, y):
                    v += nxt[x + 1]
                if y + 1 <= H and blk(x, y + 1):
                    v += cur[x]
                nxt[x] = v % MOD
                total += v
        total %= MOD
        cur = nxt
    return total % MOD

if __name__ == "__main__":
    W, H, L, R, D, U = map(int, sys.argv[1:7])
    print(brute(W, H, L, R, D, U))