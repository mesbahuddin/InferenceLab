import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    contests = []
    M = 1
    for _ in range(N):
        L = int(data[pos]); R = int(data[pos + 1]); pos += 2
        contests.append((L, R))
        if R > M: M = R
    Q = int(data[pos]); pos += 1
    queries = []
    for _ in range(Q):
        x = int(data[pos]); pos += 1
        queries.append(x)
        if x > M: M = x

    size = 1
    while size < M:
        size <<= 1
    height = size.bit_length() - 1

    mx = [0] * (2 * size)
    lz = [0] * (2 * size)

    # Build: leaf for x (1..M) is at index size + x - 1; value = G(x) = x
    for x in range(1, M + 1):
        mx[size + x - 1] = x
    for i in range(size - 1, 0, -1):
        a = mx[i * 2]
        b = mx[i * 2 + 1]
        mx[i] = a if a >= b else b

    mx_l = mx
    lz_l = lz
    sz = size

    # Inline helpers via closures are slow; use local-scoped loops.

    for L, R in contests:
        # ---- find first x with G(x) >= L ----
        if mx_l[1] < L:
            continue
        node = 1
        while node < sz:
            v = lz_l[node]
            if v:
                lc = node * 2
                rc = lc + 1
                mx_l[lc] += v
                lz_l[lc] += v
                mx_l[rc] += v
                lz_l[rc] += v
                lz_l[node] = 0
            lc = node * 2
            if mx_l[lc] >= L:
                node = lc
            else:
                node = lc + 1
        a = node - sz + 1

        # ---- find first x with G(x) > R (i.e., >= R+1) ----
        if mx_l[1] <= R:
            b = M
        else:
            node = 1
            target = R + 1
            while node < sz:
                v = lz_l[node]
                if v:
                    lc = node * 2
                    rc = lc + 1
                    mx_l[lc] += v
                    lz_l[lc] += v
                    mx_l[rc] += v
                    lz_l[rc] += v
                    lz_l[node] = 0
                lc = node * 2
                if mx_l[lc] >= target:
                    node = lc
                else:
                    node = lc + 1
            b = node - sz  # first x with G(x) > R minus 1

        if b < a:
            continue

        # ---- range add [a, b] += 1 ----
        l = a + sz - 1
        r = b + sz - 1
        l0 = l
        r0 = r
        # push down boundary paths (top-down)
        for s in range(height, 0, -1):
            n = l0 >> s
            v = lz_l[n]
            if v:
                lc = n * 2
                rc = lc + 1
                mx_l[lc] += v
                lz_l[lc] += v
                mx_l[rc] += v
                lz_l[rc] += v
                lz_l[n] = 0
            n = r0 >> s
            v = lz_l[n]
            if v:
                lc = n * 2
                rc = lc + 1
                mx_l[lc] += v
                lz_l[lc] += v
                mx_l[rc] += v
                lz_l[rc] += v
                lz_l[n] = 0
        # apply to covering nodes
        while l <= r:
            if l & 1:
                mx_l[l] += 1
                if l < sz:
                    lz_l[l] += 1
                l += 1
            if not (r & 1):
                mx_l[r] += 1
                if r < sz:
                    lz_l[r] += 1
                r -= 1
            l >>= 1
            r >>= 1
        # pull up boundary paths (bottom-up); skip covering nodes directly applied
        for s in range(1, height + 1):
            n = l0 >> s
            if lz_l[n] == 0:
                a1 = mx_l[n * 2]
                b1 = mx_l[n * 2 + 1]
                mx_l[n] = a1 if a1 >= b1 else b1
            n = r0 >> s
            if n != (l0 >> s) and lz_l[n] == 0:
                a1 = mx_l[n * 2]
                b1 = mx_l[n * 2 + 1]
                mx_l[n] = a1 if a1 >= b1 else b1

    out = []
    for x in queries:
        leaf = sz + x - 1
        for s in range(height, 0, -1):
            n = leaf >> s
            v = lz_l[n]
            if v:
                lc = n * 2
                rc = lc + 1
                mx_l[lc] += v
                lz_l[lc] += v
                mx_l[rc] += v
                lz_l[rc] += v
                lz_l[n] = 0
        out.append(str(mx_l[leaf]))

    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
