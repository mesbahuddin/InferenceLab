import sys

def main():
    data = sys.stdin.buffer.read().split()
    ptr = 0
    N = int(data[ptr]); ptr += 1

    # contests stored flat; we only need L and R+1 per contest
    Ls = [0] * N
    Rs = [0] * N
    for i in range(N):
        Ls[i] = int(data[ptr]); ptr += 1
        Rs[i] = int(data[ptr]) + 1; ptr += 1  # store R+1

    Q = int(data[ptr]); ptr += 1
    queries = data[ptr:ptr + Q]
    qs = list(map(int, queries))

    xs = sorted(set(qs))
    M = len(xs)

    tree = [0] * (M + 1)
    w = [0] * (M + 1)
    prev = 0
    for i in range(M):
        x = xs[i]
        wi = x - prev
        prev = x
        w[i + 1] = wi
        tree[i + 1] = wi
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]

    bit = 1
    while (bit << 1) <= M:
        bit <<= 1

    # find_first(V): smallest 1-based index i with prefix(i) >= V, else M+1
    def find_first(V, tree=tree, M=M, bit=bit):
        pos = 0
        k = V
        b = bit
        while b:
            nxt = pos + b
            if nxt <= M and tree[nxt] < k:
                pos = nxt
                k -= tree[nxt]
            b >>= 1
        return pos + 1

    for idx in range(N):
        L = Ls[idx]
        R1 = Rs[idx]
        a = find_first(L)
        if a > M:
            continue
        b = find_first(R1)
        if a < b:
            w[a] += 1
            i = a
            while i <= M:
                tree[i] += 1
                i += i & -i
            if b <= M:
                w[b] -= 1
                i = b
                while i <= M:
                    tree[i] -= 1
                    i += i & -i

    # final prefix sums give final rating for each distinct starting value
    res = {}
    s = 0
    for i in range(1, M + 1):
        s += w[i]
        res[xs[i - 1]] = s

    out = [str(res[q]) for q in qs]
    sys.stdout.buffer.write("\n".join(out).encode())

main()