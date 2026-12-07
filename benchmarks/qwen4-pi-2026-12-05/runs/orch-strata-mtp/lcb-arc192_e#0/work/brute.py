import sys

def main():
    data = sys.stdin.buffer.read().split()
    W, H, L, R, D, U = map(int, data[:6])
    MOD = 998244353
    f = [[0] * (H + 1) for _ in range(W + 1)]
    total = 0
    for x in range(W + 1):
        fx = f[x]
        for y in range(H + 1):
            if L <= x <= R and D <= y <= U:
                continue
            v = 1
            if x > 0 and not (L <= x - 1 <= R and D <= y <= U):
                v += f[x - 1][y]
            if y > 0 and not (L <= x <= R and D <= y - 1 <= U):
                v += fx[y - 1]
            fx[y] = v % MOD
            total += v
    print(total % MOD)

main()