import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = data[idx:idx+k]; idx += k
        dice.append((k, Counter(map(int, vals))))
    best = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            k1, c1 = dice[i]
            k2, c2 = dice[j]
            if len(c2) < len(c1):
                c1, c2 = c2, c1
            s = 0
            for v, cnt in c1.items():
                c = c2.get(v)
                if c:
                    s += cnt * c
            p = s / (k1 * k2)
            if p > best:
                best = p
    print("%.15f" % best)

main()