from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        if n == 0 or m == 0:
            return 0

        # diagonal directions: (dr, dc)
        dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        # clockwise 90-degree turn of a direction: (dr, dc) -> (dc, -dr)
        cw = []
        for dr, dc in dirs:
            nr, nc = dc, -dr
            for j, (r2, c2) in enumerate(dirs):
                if r2 == nr and c2 == nc:
                    cw.append(j)
                    break
        # cyclic rule: after 1 -> 2, after 2 -> 0, after 0 -> 2
        NEXTV = {1: 2, 2: 0, 0: 2}

        def compute_run(dr, dc, phases):
            # run[p][r][c] = number of consecutive cells starting at (r,c) along
            # (dr,dc), where the first cell must equal phase p and the rule
            # (after 1->2, after 2->0, after 0->2) is then followed.
            run = {p: [[0] * m for _ in range(n)] for p in phases}
            rs = range(n - 1, -1, -1) if dr == 1 else range(n)
            cs = range(m - 1, -1, -1) if dc == 1 else range(m)
            for r in rs:
                grid_row = grid[r]
                for c in cs:
                    g = grid_row[c]
                    nr = r + dr
                    nc = c + dc
                    has_next = 0 <= nr < n and 0 <= nc < m
                    for p in phases:
                        if g != p:
                            run[p][r][c] = 0
                        elif has_next:
                            run[p][r][c] = 1 + run[NEXTV[p]][nr][nc]
                        else:
                            run[p][r][c] = 1
            return run

        best = 0
        for d1 in range(4):
            dr1, dc1 = dirs[d1]
            d2 = cw[d1]
            dr2, dc2 = dirs[d2]
            runA = compute_run(dr1, dc1, (1, 2, 0))
            runB = compute_run(dr2, dc2, (2, 0))
            run1 = runA[1]
            r_2 = runB[2]
            r_0 = runB[0]
            for r in range(n):
                grid_row = grid[r]
                run1_row = run1[r]
                for c in range(m):
                    if grid_row[c] != 1:
                        continue
                    L = run1_row[c]
                    if L > best:
                        best = L
                    # try each possible turn point (t >= 1)
                    for t in range(1, L):
                        rt = r + t * dr1
                        ct = c + t * dc1
                        if t & 1:
                            suffix = r_2[rt][ct]
                        else:
                            suffix = r_0[rt][ct]
                        total = t + suffix
                        if total > best:
                            best = total
        return best
