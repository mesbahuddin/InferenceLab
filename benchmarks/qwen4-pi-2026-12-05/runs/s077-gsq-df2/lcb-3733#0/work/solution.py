from typing import List
import sys

class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        # Clockwise cycle of diagonal directions: SE -> SW -> NW -> NE -> SE
        dirs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]

        sys.setrecursionlimit(10000)
        memo = {}

        def go(r, c, d, turned):
            # Max number of additional cells after (r, c), starting at (r, c)
            # with direction d, where `turned` says the single clockwise turn
            # has already been used.
            key = (r, c, d, turned)
            res = memo.get(key)
            if res is not None:
                return res
            nxt = 0 if grid[r][c] == 2 else 2  # sequence: 1, 2, 0, 2, 0, ...
            best = 0
            dr, dc = dirs[d]
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == nxt:
                best = 1 + go(nr, nc, d, turned)
            if not turned:
                nd = (d + 1) & 3
                dr, dc = dirs[nd]
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == nxt:
                    v = 1 + go(nr, nc, nd, True)
                    if v > best:
                        best = v
            memo[key] = best
            return best

        ans = 0
        for i in range(n):
            row = grid[i]
            for j in range(m):
                if row[j] == 1:
                    ans = max(ans, 1)
                    for d in range(4):
                        v = 1 + go(i, j, d, False)
                        if v > ans:
                            ans = v
        return ans