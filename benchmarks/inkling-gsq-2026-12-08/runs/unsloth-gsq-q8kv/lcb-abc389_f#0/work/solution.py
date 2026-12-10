import sys


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos])
    pos += 1
    contests = []
    for i in range(N):
        L = int(data[pos])
        R = int(data[pos + 1])
        pos += 2
        contests.append((L, R))
    Q = int(data[pos])
    pos += 1
    queries = []
    for i in range(Q):
        X = int(data[pos])
        pos += 1
        queries.append((X, i))
    queries.sort(key=lambda t: t[0])
    n = Q
    g = [x for x, _ in queries]  # sorted ascending

    max_tree = [0] * (4 * n)
    lazy = [0] * (4 * n)

    def build(node, nl, nr):
        if nl == nr:
            max_tree[node] = g[nl]
            lazy[node] = 0
            return
        mid = (nl + nr) // 2
        build(node * 2, nl, mid)
        build(node * 2 + 1, mid + 1, nr)
        max_tree[node] = max(max_tree[node * 2], max_tree[node * 2 + 1])

    def push(node):
        if lazy[node]:
            max_tree[node * 2] += lazy[node]
            max_tree[node * 2 + 1] += lazy[node]
            lazy[node * 2] += lazy[node]
            lazy[node * 2 + 1] += lazy[node]
            lazy[node] = 0

    def update(node, nl, nr, l, r, delta):
        if r < nl or nr < l:
            return
        if l <= nl and nr <= r:
            max_tree[node] += delta
            lazy[node] += delta
            return
        push(node)
        mid = (nl + nr) // 2
        update(node * 2, nl, mid, l, r, delta)
        update(node * 2 + 1, mid + 1, nr, l, r, delta)
        max_tree[node] = max(max_tree[node * 2], max_tree[node * 2 + 1])

    def find_first(t):
        # first index with g[idx] >= t, or n if none
        node = 1
        nl = 0
        nr = n - 1
        pending = 0
        while True:
            if max_tree[node] + pending < t:
                return n
            if nl == nr:
                return nl
            mid = (nl + nr) // 2
            left = node * 2
            add = pending + lazy[node]
            if max_tree[left] + add >= t:
                node = left
                nr = mid
                pending = add
            else:
                node = node * 2 + 1
                nl = mid + 1
                pending = add

    def query_point(idx):
        # g[idx] without mutating
        node = 1
        nl = 0
        nr = n - 1
        pending = 0
        while nl < nr:
            if lazy[node]:
                pending += lazy[node]
            mid = (nl + nr) // 2
            if idx <= mid:
                node = node * 2
                nr = mid
            else:
                node = node * 2 + 1
                nl = mid + 1
        return max_tree[node] + pending

    build(1, 0, n - 1)

    for L, R in contests:
        j1 = find_first(L)
        if j1 >= n:
            continue
        j_after = find_first(R + 1)
        j2 = j_after - 1
        if j2 < j1:
            continue
        update(1, 0, n - 1, j1, j2, 1)

    answers = [None] * Q
    for j in range(n):
        final = query_point(j)
        answers[queries[j][1]] = final

    out = "\n".join(str(a) for a in answers)
    sys.stdout.buffer.write(out.encode("utf-8"))


if __name__ == "__main__":
    main()
