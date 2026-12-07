import sys
from collections import defaultdict


def brute(N, W, blocks, queries):
    # blocks: list of (x, y) for blocks 1..N. queries: list of (T, A).
    col = defaultdict(list)  # x -> sorted list of (y, id)
    for i, (x, y) in enumerate(blocks, 1):
        col[x].append([y, i])
    for x in col:
        col[x].sort()
    alive = set(range(1, N + 1))
    maxT = max(t for t, a in queries)
    ans = [None] * len(queries)
    for t in range(1, maxT + 1):
        # 1) removal: if the entire bottom row is filled, remove bottom-row blocks
        full = all(
            len(col[x]) > 0 and col[x][0][0] == 1 for x in range(1, W + 1)
        )
        if full:
            for x in range(1, W + 1):
                y, i = col[x].pop(0)
                alive.discard(i)
        # 2) fall, bottom to top, each block moves down 1 if unsupported
        for x in range(1, W + 1):
            c = col[x]
            pos_below = 0  # new position of block below (0 = nothing processed yet)
            for k in range(len(c)):
                y, i = c[k]
                if y != 1 and y != pos_below + 1:
                    c[k][0] = y - 1
                pos_below = c[k][0]
        for qi, (t2, a) in enumerate(queries):
            if t2 == t and ans[qi] is None:
                ans[qi] = a in alive
    # answers at T+0.5 = state after T steps
    res = []
    for qi, (t, a) in enumerate(queries):
        if ans[qi] is None:
            res.append("Yes" if a in alive else "No")
        else:
            res.append("Yes" if ans[qi] else "No")
    return res


if __name__ == "__main__":
    data = sys.stdin.read().split()
    p = 0
    N = int(data[p]); W = int(data[p + 1]); p += 2
    blocks = []
    for _ in range(N):
        blocks.append((int(data[p]), int(data[p + 1]))); p += 2
    Q = int(data[p]); p += 1
    queries = []
    for _ in range(Q):
        queries.append((int(data[p]), int(data[p + 1]))); p += 2
    print("\n".join(brute(N, W, blocks, queries)))