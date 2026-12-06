from typing import List
import sys


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        # Clockwise order of diagonal directions: right-down, left-down,
        # left-up, right-up. A clockwise 90-degree turn maps d -> (d+1) % 4.
        dirs = ((1, 1), (1, -1), (-1, -1), (-1, 1))
        sys.setrecursionlimit(10000)

        memo = {}

        def dfs(i, j, d, turned):
            # Longest valid segment starting at (i, j); grid[i][j] is already
            # matched. `turned` tells whether the clockwise turn was used.
            key = (i, j, d, turned)
            r = memo.get(key)
            if r is not None:
                return r
            nxt = 0 if grid[i][j] == 2 else 2
            best = 1
            # Continue straight.
            ni, nj = i + dirs[d][0], j + dirs[d][1]
            if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == nxt:
                r = 1 + dfs(ni, nj, d, turned)
                if r > best:
                    best = r
            # Turn clockwise 90 degrees at the current cell (only if unused).
            if not turned:
                d2 = (d + 1) & 3
                ni, nj = i + dirs[d2][0], j + dirs[d2][1]
                if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == nxt:
                    r = 1 + dfs(ni, nj, d2, True)
                    if r > best:
                        best = r
            memo[key] = best
            return best

        ans = 0
        for i in range(n):
            for j in range(m):
                if grid[i][j] == 1:
                    for d in range(4):
                        r = dfs(i, j, d, False)
                        if r > ans:
                            ans = r
        return ans