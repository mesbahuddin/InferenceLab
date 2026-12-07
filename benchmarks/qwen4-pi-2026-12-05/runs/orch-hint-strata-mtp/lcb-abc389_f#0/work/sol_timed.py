import sys, time
_t0=time.perf_counter()


def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0])
    p = 1
    toks = list(map(int, data[p:p + 2 * N]))
    p += 2 * N
    Q = int(data[p]); p += 1
    _t1=time.perf_counter(); print('read+toks', _t1-_t0, file=sys.stderr)

    V = 500000
    size = 1 << 19          # 524288 >= V+1 leaves (index 0..V used)
    NEG = -(1 << 60)

    M = [NEG] * (2 * size)
    M[size:size + V + 1] = range(V + 1)                # leaf x holds T(x) = x
    M[size] = NEG                                      # leaf 0 unused
    for v in range(size - 1, 0, -1):                   # build max-tree
        l = M[v + v]; r = M[v + v + 1]
        M[v] = l if l >= r else r
    lz = [0] * (2 * size)
    _t2=time.perf_counter(); print('init', _t2-_t1, file=sys.stderr)   # pending add at node (already included in M[v])

    diff = [0] * (V + 3)
    t1 = 1                  # current T(1)

    i = 0
    for _ in range(N):
        L = toks[i]; R = toks[i + 1]; i += 2
        RL = R + 1
        if RL <= t1:                    # T(1) > R already: contest applies to no x
            continue
        if M[1] < L:                    # T(V) < L: contest applies to no x
            continue
        if L <= t1:
            a = 1
        else:
            v = 1; acc = 0
            while v < size:
                acc += lz[v]
                w = v + v
                v = w if acc + M[w] >= L else w + 1
            a = v - size
        if M[1] >= RL:
            v = 1; acc = 0
            while v < size:
                acc += lz[v]
                w = v + v
                v = w if acc + M[w] >= RL else w + 1
            b = v - size - 1
            if b > V:
                b = V
        else:
            b = V
        if a > b:
            continue
        diff[a] += 1
        diff[b + 1] -= 1
        if a == 1:
            t1 += 1
        # range add +1 on [a, b]
        l = a + size
        r = b + size + 1
        la = l; ra = r
        while l < r:
            if l & 1:
                lz[l] += 1; M[l] += 1
                l += 1
            if r & 1:
                r -= 1
                lz[r] += 1; M[r] += 1
            l >>= 1; r >>= 1
        v = la >> 1
        while v:
            lf = M[v + v]; rt = M[v + v + 1]
            M[v] = lz[v] + (lf if lf >= rt else rt)
            v >>= 1
        v = (ra - 1) >> 1
        while v:
            lf = M[v + v]; rt = M[v + v + 1]
            M[v] = lz[v] + (lf if lf >= rt else rt)
            v >>= 1

    _t3=time.perf_counter(); print('contest loop', _t3-_t2, file=sys.stderr)
    # prefix sums of diff -> cnt(x); answer = x + cnt(x)
    try:
        import numpy as np
        d = np.array(diff[:V + 1], dtype=np.int64)
        np.cumsum(d, out=d)
        qs = np.array(data[p:p + Q], dtype=np.int64)  # bytes -> int? need conversion
        ans = qs + d[qs]
        sys.stdout.buffer.write(("\n".join(map(str, ans.tolist()))).encode())
    except ImportError:
        c = 0
        for x in range(1, V + 1):
            c += diff[x]
            diff[x] = c
        out = []
        ap = out.append
        for j in range(Q):
            x = int(data[p + j])
            ap(x + diff[x])
        sys.stdout.buffer.write("\n".join(map(str, out)).encode())


if __name__ == "__main__":
    main()
    print("total", time.perf_counter()-_t0, file=sys.stderr)