import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    dices = []
    for _ in range(N):
        K = int(data[idx]); idx += 1
        counts = Counter()
        for _ in range(K):
            a = int(data[idx]); idx += 1
            counts[a] += 1
        dices.append((K, counts))
    best = 0.0
    for i in range(N):
        Ki, ci = dices[i]
        for j in range(i + 1, N):
            Kj, cj = dices[j]
            # iterate over smaller dict
            if len(ci) > len(cj):
                ci, cj = cj, ci
            dot = 0
            for a, c in ci.items():
                c2 = cj.get(a)
                if c2:
                    dot += c * c2
            p = dot / (Ki * Kj)
            if p > best:
                best = p
    print("{:.12f}".format(best))

if __name__ == "__main__":
    main()
