from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        # Clockwise order of diagonal directions: (dr, dc) -> (dc, -dr) is a
        # clockwise 90-degree turn, i.e. dir index +1 (mod 4) below.
        dirs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
        nxt = (2, 2, 0)  # next value in 1,2,0,2,0,... for cells with value 0,1,2

        # F[d][i][j]: longest no-turn segment starting at (i,j) moving in
        # direction dirs[d] (includes (i,j)); works for any start value.
        F = [[[0] * m for _ in range(n)] for _ in range(4)]
        for d, (dr, dc) in enumerate(dirs):
            Fd = F[d]
            rows = range(n - 1, -1, -1) if dr == 1 else range(n)
            cols = range(m - 1, -1, -1) if dc == 1 else range(m)
            for i in rows:
                gi = grid[i]
                Fdi = Fd[i]
                ni = i + dr
                if 0 <= ni < n:
                    Fni = Fd[ni]
                    gni = grid[ni]
                    for j in cols:
                        nj = j + dc
                        if 0 <= nj < m and gni[nj] == nxt[gi[j]]:
                            Fdi[j] = 1 + Fni[nj]
                        else:
                            Fdi[j] = 1
                else:
                    for j in cols:
                        Fdi[j] = 1

        # G[d][i][j]: longest straight segment ENDING at (i,j) arriving with
        # direction dirs[d], whose start cell holds a 1. 0 if no valid chain.
        G = [[[0] * m for _ in range(n)] for _ in range(4)]
        for d, (dr, dc) in enumerate(dirs):
            Gd = G[d]
            rows = range(n) if dr == 1 else range(n - 1, -1, -1)
            cols = range(m) if dc == 1 else range(m - 1, -1, -1)
            for i in rows:
                gi = grid[i]
                Gdi = Gd[i]
                pi = i - dr
                has_pred = 0 <= pi < n
                if has_pred:
                    Gpi = Gd[pi]
                    gpi = grid[pi]
                    for j in cols:
                        v = gi[j]
                        if v == 1:
                            Gdi[j] = 1
                        else:
                            pj = j - dc
                            if 0 <= pj < m:
                                gp = Gpi[pj]
                                if gp and nxt[gpi[pj]] == v:
                                    Gdi[j] = gp + 1
                else:
                    for j in cols:
                        if gi[j] == 1:
                            Gdi[j] = 1

        ans = 0
        # No-turn segments: must start at a 1.
        for i in range(n):
            gi = grid[i]
            for j in range(m):
                if gi[j] == 1:
                    v = F[0][i][j]
                    if v > ans:
                        ans = v
                    v = F[1][i][j]
                    if v > ans:
                        ans = v
                    v = F[2][i][j]
                    if v > ans:
                        ans = v
                    v = F[3][i][j]
                    if v > ans:
                        ans = v
        # One clockwise turn: incoming direction d, outgoing direction (d+1)%4,
        # turn cell shared.
        for i in range(n):
            for j in range(m):
                for d in range(4):
                    g = G[d][i][j]
                    if g:
                        v = g + F[(d + 1) & 3][i][j] - 1
                        if v > ans:
                            ans = v
        return ans