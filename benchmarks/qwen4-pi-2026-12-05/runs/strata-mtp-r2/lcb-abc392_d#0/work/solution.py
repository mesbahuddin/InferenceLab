import sys
from collections import Counter


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    dice = []  # (face_count_dict, K)
    for _ in range(n):
        k = int(data[pos]); pos += 1
        vals = list(map(int, data[pos:pos + k])); pos += k
        dice.append((Counter(vals), k))

    best = 0.0
    for i in range(n):
        ci, ki = dice[i]
        for j in range(i + 1, n):
            cj, kj = dice[j]
            # iterate over the die with fewer distinct faces
            if len(ci) <= len(cj):
                small, big = ci, cj
            else:
                small, big = cj, ci
            get = big.get
            s = 0
            for v, cnt in small.items():
                x = get(v)
                if x:
                    s += cnt * x
            p = s / (ki * kj)
            if p > best:
                best = p

    sys.stdout.write("%.15f\n" % best)


main()