from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        # directions: 0 = down-right, 1 = down-left, 2 = up-right, 3 = up-left
        dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        # clockwise rotation (visual, row grows down): (dr, dc) -> (dc, -dr)
        cw = [1, 2, 3, 0]

        # F[d][i][j] = longest straight run starting at (i, j) along direction d
        # (cell (i,j) included). Sequence pattern: 1 (pos 0), 2 (odd pos), 0 (even pos >= 2).
        F = [[[1] * m for i in range(n)] for d in range(4)]
        # B[d][i][j] = longest straight run ending at (i, j) along direction d
        # whose first cell is 1.
        B = [[[0] * m for i in range(n)] for d in range(4)]

        for d in range(4):
            dr, dc = dirs[d]
            Fd = F[d]
            Bd = B[d]
            # forward: need (i+dr, j+dc) computed before (i, j)
            i_rng = range(n - 1, -1, -1) if dr == 1 else range(n)
            j_rng = range(m - 1, -1, -1) if dc == 1 else range(m)
            pi_rng = range(n) if dr == 1 else range(n - 1, -1, -1)
            pj_rng = range(m) if dc == 1 else range(m - 1, -1, -1)
            for i in i_rng:
                ni = i + dr
                inb = 0 <= ni < n
                for j in j_rng:
                    v = grid[i][j]
                    nj = j + dc
                    if inb and 0 <= nj < m:
                        nv = grid[ni][nj]
                        if (v == 1 and nv == 2) or (v == 2 and nv == 0) or (v == 0 and nv == 2):
                            Fd[i][j] = 1 + Fd[ni][nj]
                        else:
                            Fd[i][j] = 1
                    else:
                        Fd[i][j] = 1
            for i in pi_rng:
                pi = i - dr
                inb = 0 <= pi < n
                for j in pj_rng:
                    pj = j - dc
                    v = grid[i][j]
                    if v == 1:
                        Bd[i][j] = 1
                    elif inb and 0 <= pj < m:
                        pv = grid[pi][pj]
                        pb = Bd[pi][pj]
                        if pb > 0 and ((v == 2 and (pv == 1 or pv == 0)) or (v == 0 and pv == 2)):
                            Bd[i][j] = 1 + pb
                        else:
                            Bd[i][j] = 0
                    else:
                        Bd[i][j] = 0

        best = 0
        for i in range(n):
            for j in range(m):
                for d in range(4):
                    b = B[d][i][j]
                    if b == 0:
                        continue
                    val = b + F[cw[d]][i][j] - 1
                    if val > best:
                        best = val
        return best
