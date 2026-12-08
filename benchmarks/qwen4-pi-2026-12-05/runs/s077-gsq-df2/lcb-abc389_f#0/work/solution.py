import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); p += 1

    M = 500000  # maximum relevant rating / starting value

    # Fenwick tree over indices 1..M.
    # Difference array D[i] = 1 for all i -> prefix_sum(D)[X] = X = initial rating.
    tree = [0] * (M + 1)
    for i in range(1, M + 1):
        tree[i] += 1
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]

    # Largest power of two <= M (for Fenwick binary search).
    LOG = 1
    while (LOG << 1) <= M:
        LOG <<= 1

    # Read contests (store, but process after building nothing else needed).
    Ls = [0] * N
    Rs = [0] * N
    for i in range(N):
        Ls[i] = int(data[p]); p += 1
        Rs[i] = int(data[p]); p += 1

    out = []
    t = tree  # local alias for speed

    for i in range(N):
        L = Ls[i]
        R = Rs[i]

        # a = smallest index with prefix(a) >= L  (== largest idx with prefix < L, +1)
        idx = 0
        rem = L
        k = LOG
        while k:
            nxt = idx + k
            if nxt <= M and t[nxt] < rem:
                idx = nxt
                rem -= t[nxt]
            k >>= 1
        a = idx + 1

        # b = largest index with prefix(b) <= R  (== largest idx with prefix < R+1)
        idx = 0
        rem = R + 1
        k = LOG
        while k:
            nxt = idx + k
            if nxt <= M and t[nxt] < rem:
                idx = nxt
                rem -= t[nxt]
            k >>= 1
        b = idx

        if a <= b:
            # D[a] += 1
            j = a
            while j <= M:
                t[j] += 1
                j += j & -j
            # D[b+1] -= 1  (only meaningful if b+1 <= M; beyond domain never read)
            if b + 1 <= M:
                j = b + 1
                while j <= M:
                    t[j] -= 1
                    j += j & -j

    Q = int(data[p]); p += 1
    for _ in range(Q):
        X = int(data[p]); p += 1
        s = 0
        j = X
        while j > 0:
            s += t[j]
            j -= j & -j
        out.append(s)

    sys.stdout.buffer.write('\n'.join(map(str, out)).encode())

main()