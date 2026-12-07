from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

        def cw(d):
            # clockwise 90-degree rotation: (dr, dc) -> (dc, -dr)
            return (d[1], -d[0])

        # G[di][i][j]: longest straight continuation starting at (i,j)
        # traveling in direction dirs[di] (no turns allowed from here on).
        G = []
        for di, (dr, dc) in enumerate(dirs):
            rows = range(n - 1, -1, -1) if dr == 1 else range(n)
            cols = range(m - 1, -1, -1) if dc == 1 else range(m)
            Gi_grid = [[0] * m for _ in range(n)]
            for i in rows:
                gi = grid[i]
                Gi = Gi_grid[i]
                ni = i + dr
                for j in cols:
                    v = gi[j]
                    # expected next value: 1 -> 2, 2 -> 0, 0 -> 2
                    exp = 0 if v == 2 else 2
                    nj = j + dc
                    g = 1
                    if 0 <= nj < m and 0 <= ni < n and grid[ni][nj] == exp:
                        g += Gi_grid[ni][nj]
                    Gi[j] = g
            G.append(Gi_grid)

        # F[di][i][j]: longest path starting at (i,j), first traveling in
        # direction dirs[di], with at most one clockwise turn allowed.
        ans = 0
        for di, (dr, dc) in enumerate(dirs):
            d2r, d2c = cw(dirs[di])
            G2 = G[dirs.index((d2r, d2c))]
            rows = range(n - 1, -1, -1) if dr == 1 else range(n)
            cols = range(m - 1, -1, -1) if dc == 1 else range(m)
            F = [[0] * m for _ in range(n)]
            for i in rows:
                gi = grid[i]
                Fi = F[i]
                ni = i + dr
                r2 = i + d2r
                if 0 <= ni < n:
                    Fni = F[ni]
                for j in cols:
                    v = gi[j]
                    exp = 0 if v == 2 else 2
                    best = 0
                    nj = j + dc
                    if 0 <= nj < m and 0 <= ni < n and grid[ni][nj] == exp:
                        # continue straight: may still turn later
                        f = Fni[nj]
                        if f > best:
                            best = f
                    j2 = j + d2c
                    if 0 <= j2 < m and 0 <= r2 < n and grid[r2][j2] == exp:
                        # turn clockwise, then go straight forever
                        g = G2[r2][j2]
                        if g > best:
                            best = g
                    Fi[j] = 1 + best
            # only cells with value 1 can start a segment
            for i in rows:
                gi = grid[i]
                Fi = F[i]
                for j in cols:
                    if gi[j] == 1 and Fi[j] > ans:
                        ans = Fi[j]
        return ans