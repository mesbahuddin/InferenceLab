import sys

def brute(W,H,L,R,D,U):
    # blocks
    blocks = set()
    for x in range(W+1):
        for y in range(H+1):
            if x < L or R < x or y < D or U < y:
                blocks.add((x,y))
    # f[x][y] = number of paths ending at (x,y)
    f = {}
    total = 0
    # process in order of increasing x+y? Need x-1,y and x,y-1. Process by x then y.
    for x in range(W+1):
        for y in range(H+1):
            if (x,y) not in blocks:
                continue
            val = 1
            if x-1 >= 0 and (x-1,y) in f:
                val += f[(x-1,y)]
            if y-1 >= 0 and (x,y-1) in f:
                val += f[(x,y-1)]
            f[(x,y)] = val % 998244353
            total += val
    return total % 998244353

if __name__ == "__main__":
    W,H,L,R,D,U = map(int, sys.stdin.read().split())
    print(brute(W,H,L,R,D,U))