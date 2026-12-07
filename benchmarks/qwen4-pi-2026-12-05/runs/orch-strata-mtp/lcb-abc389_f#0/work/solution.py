import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    M = 500000
    LOG = 1 << 19  # 524288 >= M
    tree = [0] * (LOG + 1)
    # steps for descending walk, from LOG down to 1
    steps = [1 << k for k in range(19, -1, -1)]
    for _ in range(n):
        L = int(data[idx]); R = int(data[idx + 1]); idx += 2
        # find lo = smallest X with X + S(X) >= L
        pos = 0; acc = 0
        for st in steps:
            np_ = pos + st
            if np_ <= M:
                t = tree[np_]
                if np_ + acc + t < L:
                    pos = np_
                    acc += t
        lo = pos + 1
        # find hi = smallest X with X + S(X) >= R+1, minus 1
        target = R + 1
        pos = 0; acc = 0
        for st in steps:
            np_ = pos + st
            if np_ <= M:
                t = tree[np_]
                if np_ + acc + t < target:
                    pos = np_
                    acc += t
        hi = pos  # (pos+1) - 1
        if lo <= hi:
            # add +1 at lo: tree update
            p = lo
            while p <= M:
                tree[p] += 1
                p += p & -p
            p = hi + 1
            if p <= M:
                while p <= M:
                    tree[p] -= 1
                    p += p & -p
    q = int(data[idx]); idx += 1
    out = []
    for _ in range(q):
        X = int(data[idx]); idx += 1
        acc = 0
        p = X
        while p > 0:
            acc += tree[p]
            p -= p & -p
        out.append(str(X + acc))
    sys.stdout.write('\n'.join(out) + '\n')

main()