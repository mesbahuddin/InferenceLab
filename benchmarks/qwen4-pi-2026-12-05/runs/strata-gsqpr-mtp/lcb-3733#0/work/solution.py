from typing import List
import sys


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        sys.setrecursionlimit(len(grid) * len(grid[0]) + 100)

        memo = {}

        def dfs(r, c, dx, dy, turned):
            """Returns the length of the longest valid continuation from (r,c)
            moving in direction (dx,dy), with `turned` indicating if we've
            already used our one clockwise turn. Does NOT count (r,c) itself."""
            key = (r, c, dx, dy, turned)
            if key in memo:
                return memo[key]

            # Determine expected value for next cell in sequence
            # Sequence: 1, 2, 0, 2, 0, 2, 0, ...
            val = grid[r][c]
            if val == 2:
                expected = 0
            else:  # val is 1 or 0
                expected = 2

            best = 0

            # Option 1: Continue in the same direction
            nr, nc = r + dx, c + dy
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == expected:
                best = 1 + dfs(nr, nc, dx, dy, turned)

            # Option 2: Turn clockwise (if not already turned)
            # Clockwise rotation in grid coords: (dx, dy) -> (dy, -dx)
            if not turned:
                ndx, ndy = dy, -dx
                nr2, nc2 = r + ndx, c + ndy
                if 0 <= nr2 < n and 0 <= nc2 < m and grid[nr2][nc2] == expected:
                    best = max(best, 1 + dfs(nr2, nc2, ndx, ndy, True))

            memo[key] = best
            return best

        ans = 0
        directions = [(1, 1), (1, -1), (-1, -1), (-1, 1)]

        for i in range(n):
            for j in range(m):
                if grid[i][j] == 1:
                    for dx, dy in directions:
                        ans = max(ans, 1 + dfs(i, j, dx, dy, False))

        return ans