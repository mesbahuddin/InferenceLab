import sys
from itertools import combinations

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        dice.append([int(t) for t in data[idx:idx+k]])
        idx += k
    best = 0.0
    for a, b in combinations(range(n), 2):
        A, B = dice[a], dice[b]
        s = sum(1 for x in A for y in B if x == y)
        p = s / (len(A) * len(B))
        if p > best:
            best = p
    print("%.15f" % best)

main()