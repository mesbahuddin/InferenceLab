from typing import List

import numpy as np

class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        g = np.array(grid, dtype=np.int8)

        dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        # clockwise 90-degree turn of a direction (screen coords: dr down, dc right)
        cw = {(1, 1): (1, -1), (1, -1): (-1, -1), (-1, -1): (-1, 1), (-1, 1): (1, 1)}

        # expected value at step k: 0 -> 1, odd -> 2, even (k>=2) -> 0
        def expected(k):
            if k == 0:
                return 1
            return 2 if (k & 1) else 0

        # Precompute straight-run lengths starting at each cell, for each direction:
        # r1: starts with expected 1, r2: starts with expected 2, r0: starts with expected 0
        r_tables = {}  # (dir) -> (r1, r2, r0) arrays
        for d in dirs:
            dr, dc = d
            r1 = np.zeros((n, m), dtype=np.int32)
            r2 = np.zeros((n, m), dtype=np.int32)
            r0 = np.zeros((n, m), dtype=np.int32)
            # iterate in reverse along the direction
            if dr > 0:
                idxs_i = range(n - 1, -1, -1)
            else:
                idxs_i = range(n)
            if dc > 0:
                idxs_j = range(m - 1, -1, -1)
            else:
                idxs_j = range(m)
            gval = g
            for i in idxs_i:
                for j in idxs_j:
                    v = gval[i, j]
                    xi, xj = i + dr, j + dc
                    valid_next = 0 <= xi < n and 0 <= xj < m
                    nr1 = r1[xi, xj] if valid_next else 0
                    nr2 = r2[xi, xj] if valid_next else 0
                    nr0 = r0[xi, xj] if valid_next else 0
                    if v == 1:
                        val1 = 1 + nr2
                        r1[i, j] = val1
                        r2[i, j] = 0
                        r0[i, j] = 0
                    elif v == 2:
                        r2[i, j] = 1 + nr0
                        r1[i, j] = 0
                        r0[i, j] = 0
                    elif v == 0:
                        r0[i, j] = 1 + nr2
                        r1[i, j] = 0
                        r2[i, j] = 0
                    else:
                        r1[i, j] = 0
                        r2[i, j] = 0
                        r0[i, j] = 0
            r_tables[d] = (r1, r2, r0)

        best = 0

        # iterate over start cells that contain 1
        ones = [(i, j) for i in range(n) for j in range(m) if g[i, j] == 1]
        for i, j in ones:
            for d1 in dirs:
                r1d1, _, _ = r_tables[d1]
                straight = r1d1[i, j]
                if straight > best:
                    best = straight
                d2 = cw[d1]
                dr1, dc1 = d1
                r1d2, r2d2, r0d2 = r_tables[d2]
                # walk the first arm
                xi, xj = i, j
                k = 0
                while True:
                    val = expected(k)
                    # validity guaranteed by the walk invariant
                    r_start = r1d2[xi, xj] if val == 1 else (r2d2[xi, xj] if val == 2 else r0d2[xi, xj])
                    cand = k + r_start
                    if cand > best:
                        best = cand
                    nx, ny = xi + dr1, xj + dc1
                    if nx < 0 or nx >= n or ny < 0 or ny >= m:
                        break
                    nxt_val = expected(k + 1)
                    if g[nx, ny] != nxt_val:
                        break
                    xi, xj = nx, ny
                    k += 1

        return best
