import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    maps = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = [int(x) for x in data[idx:idx + k]]
        idx += k
        dice.append(vals)
        m = {}
        for v in vals:
            m[v] = m.get(v, 0) + 1
        maps.append(m)

    best = 0.0
    for i in range(n):
        ki = len(dice[i])
        mi = maps[i]
        for j in range(i + 1, n):
            kj = len(dice[j])
            mj = maps[j]
            # iterate over faces of the smaller die
            if ki <= kj:
                faces, other = dice[i], mj
            else:
                faces, other = dice[j], mi
            s = 0
            get = other.get
            for v in faces:
                c = get(v)
                if c is not None:
                    s += c
            p = s / (ki * kj)
            if p > best:
                best = p

    sys.stdout.write("%.15f\n" % best)

main()