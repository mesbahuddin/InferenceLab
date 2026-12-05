import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    counters = []
    ks = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = data[idx:idx+k]; idx += k
        counters.append(Counter(vals))
        ks.append(k)
    best = 0.0
    for i in range(n):
        ci = counters[i]
        ki = ks[i]
        for j in range(i+1, n):
            cj = counters[j]
            # iterate over smaller counter
            if len(ci) > len(cj):
                ci, cj = cj, ci
            s = 0
            get = cj.get
            for v, c in ci.items():
                o = get(v)
                if o:
                    s += c * o
            p = s / (ks[i] * ks[j])
            if p > best:
                best = p
    print(best)

main()