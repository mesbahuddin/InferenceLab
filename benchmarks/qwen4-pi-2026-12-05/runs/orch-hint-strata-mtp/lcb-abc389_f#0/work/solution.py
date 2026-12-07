import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1
    V = 500000
    n = 1 << 19  # power-of-two padding; T(x) = x + prefix_d(x) is monotone in x

    # Fenwick tree over diff array d: cnt(x) = prefix_d(x), T(x) = x + cnt(x).
    # Contest (L,R) applies to the contiguous start-range [a,b]:
    #   a = first x with T(x) >= L,  b = last x with T(x) <= R  (= c-1,
    #   c = first x with T(x) > R, found by BIT binary-lifting descent).
    # Each contest: two point updates d[a]+=1, d[b+1]-=1  (O(log V) tight loop)
    # plus one fused descent finding both crossings at once (O(log V)).
    tree = [0] * (n + 1)
    steps = (262144, 131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024,
             512, 256, 128, 64, 32, 16, 8, 4, 2, 1)
    diff = [0] * (n + 2)
    applied = 0
    qpos = p + 2 * N
    pairs = zip(map(int, data[p:p + 2 * N: 2]), map(int, data[p + 1:p + 2 * N: 2]))
    for L, R in pairs:
        RL = R + 1
        t1 = 1 + tree[1]          # T(1); monotone => no contest applies below t1
        if RL <= t1 or V + applied < L:   # V+applied = max T(x) = T(V)
            continue
        # fused binary-lifting descent: a-1 = largest x with T(x) < L,
        # b = largest x with T(x) < RL   (test is candidate + prefix >= K)
        q1 = 0; c1 = 0
        q2 = 0; c2 = 0
        for s in steps:
            q = q1 + s
            v = c1 + tree[q]
            if q + v < L:
                q1 = q; c1 = v
            q = q2 + s
            v = c2 + tree[q]
            if q + v < RL:
                q2 = q; c2 = v
        a = q1 + 1
        b = q2
        if a > b:
            continue
        applied += 1
        diff[a] += 1
        i = a
        while i <= n:
            tree[i] += 1
            i += i & -i
        bb = b + 1
        if bb <= n:
            diff[bb] -= 1
            i = bb
            while i <= n:
                tree[i] -= 1
                i += i & -i

    # cnt(x) = prefix of diff; answers are x + cnt(x)
    try:
        import numpy as np
        cum = np.cumsum(np.array(diff[:V + 1], dtype=np.int64))
        p = qpos
        Q = int(data[p]); p += 1
        out = []
        ap = out.append
        for tok in data[p:p + Q]:
            x = int(tok)
            ap(str(x + int(cum[x])))
        sys.stdout.buffer.write("\n".join(out).encode())
    except ImportError:
        s = 0
        for i in range(1, V + 1):
            s += diff[i]
            diff[i] = s
        p = qpos
        Q = int(data[p]); p += 1
        out = []
        ap = out.append
        for tok in data[p:p + Q]:
            x = int(tok)
            ap(str(x + diff[x]))
        sys.stdout.buffer.write("\n".join(out).encode())

if __name__ == "__main__":
    main()