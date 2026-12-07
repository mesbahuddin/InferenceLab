import sys

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data[:6])
    MOD = 998244353

    def inside(x, y):
        return 0 <= x <= W and 0 <= y <= H and not (L <= x <= R and D <= y <= U)

    # f[x][y] = number of walks starting at (x,y); process rows top-down?
    # Recurrence uses right and up neighbors -> iterate y from H down to 0,
    # and within a row x from W down to 0.
    prev = {}  # f values of row y+1
    total = 0
    for y in range(H, -1, -1):
        cur = {}
        rowsum = 0
        for x in range(W, -1, -1):
            if not inside(x, y):
                continue
            v = 1
            if inside(x + 1, y):
                v += cur[x + 1]
            if inside(x, y + 1):
                v += prev[x]
            v %= MOD
            cur[x] = v
            rowsum += v
        total = (total + rowsum) % MOD
        prev = cur
    print(total % MOD)

main()