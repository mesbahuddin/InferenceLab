import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        cnt = {}
        for t in range(k):
            v = int(data[idx + t])
            cnt[v] = cnt.get(v, 0) + 1
        idx += k
        dice.append((cnt, k))

    best = 0.0
    for i in range(n):
        di, ki = dice[i]
        for j in range(i + 1, n):
            dj, kj = dice[j]
            if ki > kj:
                small, large = di, dj
                ks, kl = ki, kj
            else:
                small, large = dj, di
                ks, kl = kj, ki
            s = 0
            g = large.get
            for v, c in small.items():
                cj = g(v)
                if cj:
                    s += c * cj
            if s:
                p = s / (ks * kl)
                if p > best:
                    best = p
    print("%.12f" % best)

main()