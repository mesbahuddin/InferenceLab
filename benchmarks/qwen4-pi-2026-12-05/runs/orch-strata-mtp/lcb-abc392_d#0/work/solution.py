import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        cnt = Counter(map(int, data[idx:idx+k]))
        idx += k
        dice.append((k, cnt))
    best = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            (ki, a), (kj, b) = dice[i], dice[j]
            if len(a) > len(b):
                a, b = b, a
            s = sum(a[v] * b[v] for v in a.keys() & b.keys())
            p = s / (ki * kj)
            if p > best:
                best = p
    print("%.15f" % best)

main()