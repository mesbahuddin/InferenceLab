import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = data[idx:idx+k]; idx += k
        cnt = {}
        for v in vals:
            cnt[v] = cnt.get(v, 0) + 1
        dice.append((k, cnt))
    best = 0.0
    for i in range(n):
        ki, ci = dice[i]
        for j in range(i+1, n):
            kj, cj = dice[j]
            # iterate over the smaller dictionary
            if len(ci) > len(cj):
                ci, cj = cj, ci
            s = 0
            for v, c in ci.items():
                c2 = cj.get(v)
                if c2:
                    s += c * c2
            p = s / (ki * kj)
            if p > best:
                best = p
    print("%.15f" % best)

main()