import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    idx = 0
    N = int(data[idx]); idx += 1
    counts = []
    Ks = []
    for _ in range(N):
        K = int(data[idx]); idx += 1
        c = Counter()
        for _ in range(K):
            c[int(data[idx])] += 1
            idx += 1
        counts.append(c)
        Ks.append(K)
    best = 0.0
    for i in range(N):
        ci = counts[i]
        Ki = Ks[i]
        for j in range(i + 1, N):
            cj = counts[j]
            # iterate over smaller dict
            if len(ci) <= len(cj):
                small, large = ci, cj
            else:
                small, large = cj, ci
            s = 0
            for v, cnt in small.items():
                cnt2 = large.get(v)
                if cnt2:
                    s += cnt * cnt2
            p = s / (Ks[i] * Ks[j])
            if p > best:
                best = p
    print("{:.15f}".format(best))

if __name__ == "__main__":
    main()
