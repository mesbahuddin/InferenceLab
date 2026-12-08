from typing import List
import sys


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        # 4 diagonal directions as (dr, dc)
        di_dirs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
        # one clockwise 90-degree turn (screen coords): (dr, dc) -> (dc, -dr)
        turn = {(1, 1): (1, -1), (1, -1): (-1, -1), (-1, -1): (-1, 1), (-1, 1): (1, 1)}

        memo = {}

        sys.setrecursionlimit(1000000)

        def dfs(r, c, di, turned):
            key = (r, c, di, turned)
            v = memo.get(key)
            if v is not None:
                return v
            cur = grid[r][c]
            # expected next value: after 2 comes 0, after 0 (or 1) comes 2
            nxt = 0 if cur == 2 else 2
            best = 1
            if turned:
                nds = (di,)
            else:
                nds = (di, turn[di])
            for nd in nds:
                nr = r + nd[0]
                nc = c + nd[1]
                if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == nxt:
                    cand = 1 + dfs(nr, nc, nd, turned or nd is not di)
                    if cand > best:
                        best = cand
            memo[key] = best
            return best

        ans = 0
        for r in range(n):
            row = grid[r]
            for c in range(m):
                if row[c] == 1:
                    for di in di_dirs:
                        v = dfs(r, c, di, False)
                        if v > ans:
                            ans = v
        return ans