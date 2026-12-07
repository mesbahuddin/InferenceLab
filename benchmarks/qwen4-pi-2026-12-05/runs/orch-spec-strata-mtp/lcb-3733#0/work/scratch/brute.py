import sys
from typing import List

sys.setrecursionlimit(1000000)


def brute_len(grid: List[List[int]]) -> int:
    n, m = len(grid), len(grid[0])
    dirs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    nxt = {0: 2, 1: 2, 2: 0}
    best = 0

    def dfs(i, j, d, turned, length):
        nonlocal best
        if length > best:
            best = length
        cur = grid[i][j]
        for t in (0, 1):
            if t and turned:
                continue
            nd = (d + t) % 4
            di, dc = dirs[nd]
            ni, nj = i + di, j + dc
            if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == nxt[cur]:
                dfs(ni, nj, nd, turned or bool(t), length + 1)

    for i in range(n):
        for j in range(m):
            if grid[i][j] == 1:
                for d in range(4):
                    dfs(i, j, d, False, 1)
    return best