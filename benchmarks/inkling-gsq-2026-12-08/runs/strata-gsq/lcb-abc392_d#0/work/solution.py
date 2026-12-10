import sys

def main():
    data = sys.stdin.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    freqs = []  # list of dict: value -> count
    Ks = []
    for _ in range(N):
        K = int(data[idx]); idx += 1
        f = {}
        for __ in range(K):
            a = int(data[idx]); idx += 1
            f[a] = f.get(a, 0) + 1
        Ks.append(K)
        freqs.append(f)
    best = 0.0
    for i in range(N):
        fi = freqs[i]
        ki = Ks[i]
        for j in range(i + 1, N):
            fj = freqs[j]
            kj = Ks[j]
            # iterate over smaller map
            if len(fi) > len(fj):
                fi_, fj_, ki_, kj_ = fj, fi, kj, ki
            else:
                fi_, fj_, ki_, kj_ = fi, fj, ki, kj
            s = 0.0
            for v, c in fi_.items():
                d = fj_.get(v)
                if d:
                    s += c * d
            p = s / (ki_ * kj_)
            if p > best:
                best = p
    print("{:.15f}".format(best))

if __name__ == "__main__":
    main()
