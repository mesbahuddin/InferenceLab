import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        cnt = {}
        for t in data[idx:idx+k]:
            v = int(t)
            cnt[v] = cnt.get(v, 0) + 1
        idx += k
        dice.append((k, cnt))
    best = 0.0
    for i in range(n):
        ki, ci = dice[i]
        for j in range(i+1, n):
            kj, dj = dice[j]
            ci2, cj = (dj, ci) if len(ci) > len(dj) else (ci, dj)
            s = 0
            g = cj.get
            for v, c in ci2.items():
                d = g(v)
                if d:
                    s += c * d
            p = s / (ki * kj)
            if p > best:
                best = p
    print("%.15f" % best)

main()