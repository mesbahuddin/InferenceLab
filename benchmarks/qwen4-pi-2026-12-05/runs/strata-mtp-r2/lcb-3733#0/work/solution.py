from typing import List
import sys


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        # Directions in clockwise order: SE, SW, NW, NE.
        # Clockwise 90-degree turn = next index mod 4.
        DIRS = ((1, 1), (1, -1), (-1, -1), (-1, 1))

        sys.setrecursionlimit(10000)
        memo = {}

        def dfs(i: int, j: int, di: int, turned: bool) -> int:
            # Longest continuation starting at (i, j), where the value of the
            # next cell is forced by grid[i][j] (1 or 0 -> expect 2, 2 -> expect 0).
            key = (i, j, di, turned)
            if key in memo:
                return memo[key]
            best = 1
            ni, nj = i + DIRS[di][0], j + DIRS[di][1]
            expected = 0 if grid[i][j] == 2 else 2
            if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == expected:
                best = 1 + dfs(ni, nj, di, turned)
                if not turned:
                    v = 1 + dfs(ni, nj, (di + 1) & 3, True)
                    if v > best:
                        best = v
            memo[key] = best
            return best

        ans = 1 if any(1 in row for row in grid) else 0
        for i in range(n):
            for j in range(m):
                if grid[i][j] == 1:
                    for di in range(4):
                        v = dfs(i, j, di, False)
                        if v > ans:
                            ans = v
        return ans