import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []   # list of (dict value->count, K)
    for _ in range(n):
        k = int(data[idx]); idx += 1
        cnt = {}
        for t in range(idx, idx + k):
            v = data[t]
            cnt[v] = cnt.get(v, 0) + 1
        idx += k
        dice.append((cnt, k))

    best = 0.0
    for i in range(n):
        di, ki = dice[i]
        for j in range(i + 1, n):
            dj, kj = dice[j]
            if len(di) > len(dj):
                di, dj = dj, di
            s = 0
            get = dj.get
            for v, c in di.items():
                c2 = get(v)
                if c2:
                    s += c * c2
            p = s / (ki * kj)
            if p > best:
                best = p
    print("%.12f" % best)

if __name__ == "__main__":
    main()