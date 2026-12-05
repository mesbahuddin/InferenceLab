import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []  # list of (K, dict face->count)
    for _ in range(n):
        k = int(data[idx]); idx += 1
        cnt = {}
        for t in range(idx, idx + k):
            v = data[t]  # keep bytes as key (fast hashing)
            cnt[v] = cnt.get(v, 0) + 1
        idx += k
        dice.append((k, cnt))

    best = 0.0
    for i in range(n):
        ki, di = dice[i]
        for j in range(i + 1, n):
            kj, dj = dice[j]
            if len(di) > len(dj):
                di, dj = dj, di
            s = 0
            get = dj.get
            for v, c in di.items():
                d = get(v)
                if d:
                    s += c * d
            p = s / (ki * kj)
            if p > best:
                best = p
    print("%.15f" % best)

main()