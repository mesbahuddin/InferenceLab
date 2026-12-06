import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    Larr = [0] * n
    Rarr = [0] * n
    for i in range(n):
        Larr[i] = int(data[p]); Rarr[i] = int(data[p + 1]); p += 2
    q = int(data[p]); p += 1
    queries = list(map(int, data[p:p + q]))

    # Segment tree over positions 0..M-1 (token for initial rating X sits at
    # position X-1 with current rating value). Values stay sorted, so the set
    # of tokens with value in [L, R] is a contiguous index range. Each contest:
    # range-add +1 on that range.
    M = 500000
    s = 1 << 19  # s >= M
    INF = 1 << 60
    size = 2 * s
    mn = [0] * size
    mx = [0] * size
    lz = [0] * size

    mn[s:s + M] = range(1, M + 1)
    mx[s:s + M] = range(1, M + 1)
    mn[s + M:] = [INF] * (s - M)
    mx[s + M:] = [INF] * (s - M)
    # build internal nodes level by level from the bottom
    t = s >> 1
    while t:
        mn[t:t + t] = [x if x < y else y for x, y in
                       zip(mn[t + t:t + t + t + t:2], mn[t + t + 1:t + t + t + t:2])]
        mx[t:t + t] = [x if x > y else y for x, y in
                       zip(mx[t + t:t + t + t + t:2], mx[t + t + 1:t + t + t + t:2])]
        t >>= 1

    for i in range(n):
        Li = Larr[i]; Ri = Rarr[i]
        # first index with value >= Li
        node = 1
        while node < s:
            z = lz[node]
            if z:
                l = node << 1; r = l | 1
                mn[l] += z; mx[l] += z; lz[l] += z
                mn[r] += z; mx[r] += z; lz[r] += z
                lz[node] = 0
            node <<= 1
            if mx[node] < Li:
                node += 1
        a = node - s
        if a >= M:
            continue  # no token reaches rating Li
        if mn[1] > Ri:
            continue  # no token has rating <= Ri
        # last index with value <= Ri
        node = 1
        while node < s:
            z = lz[node]
            if z:
                l = node << 1; r = l | 1
                mn[l] += z; mx[l] += z; lz[l] += z
                mn[r] += z; mx[r] += z; lz[r] += z
                lz[node] = 0
            node = (node << 1) | 1
            if mn[node] > Ri:
                node ^= 1
        b = node - s
        if a > b:
            continue  # empty range

        # range add +1 on [a, b]
        l = a + s; r = b + s + 1
        la = l; lb = r - 1
        while l < r:
            if l & 1:
                mn[l] += 1; mx[l] += 1; lz[l] += 1
                l += 1
            if r & 1:
                r -= 1
                mn[r] += 1; mx[r] += 1; lz[r] += 1
            l >>= 1; r >>= 1
        j = la >> 1
        while j:
            l2 = j << 1; r2 = l2 | 1
            z = lz[j]
            x = mn[l2]; y = mn[r2]
            mn[j] = (x if x < y else y) + z
            x = mx[l2]; y = mx[r2]
            mx[j] = (x if x > y else y) + z
            j >>= 1
        j = lb >> 1
        while j:
            l2 = j << 1; r2 = l2 | 1
            z = lz[j]
            x = mn[l2]; y = mn[r2]
            mn[j] = (x if x < y else y) + z
            x = mx[l2]; y = mx[r2]
            mx[j] = (x if x > y else y) + z
            j >>= 1

    # push all pending lazy values down (parents have smaller index than children)
    for i in range(1, s):
        z = lz[i]
        if z:
            l = i << 1; r = l | 1
            mn[l] += z; mx[l] += z; lz[l] += z
            mn[r] += z; mx[r] += z; lz[r] += z

    out = [mn[s + X - 1] for X in queries]
    sys.stdout.buffer.write(('\n'.join(map(str, out)) + '\n').encode())

main()