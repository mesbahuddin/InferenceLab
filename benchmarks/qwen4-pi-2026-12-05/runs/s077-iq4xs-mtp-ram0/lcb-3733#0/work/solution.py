from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        # Directions ordered so that cw(d) = dirs[(d+1) % 4]:
        # SE -> SW -> NW -> NE -> SE  (clockwise 90-degree turns)
        dirs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
        # Next value in the sequence 1, 2, 0, 2, 0, ... given current value
        nxt = {0: 2, 1: 2, 2: 0}

        # straight[d][i][j]: longest valid straight run starting at (i, j)
        # moving in dirs[d] following the sequence (no turns).
        straight = []
        for dr, dc in dirs:
            arr = [[1] * m for _ in range(n)]
            rows = range(n - 1, -1, -1) if dr == 1 else range(n)
            for i in rows:
                ni = i + dr
                if 0 <= ni < n:
                    gi, gni = grid[i], grid[ni]
                    ai, ani = arr[i], arr[ni]
                    for j in range(m):
                        jj = j + dc
                        if 0 <= jj < m and gni[jj] == nxt[gi[j]]:
                            ai[j] = 1 + ani[jj]
            straight.append(arr)

        ans = 0
        for d in range(4):
            dr, dc = dirs[d]
            scw = straight[(d + 1) & 3]
            # f[i][j]: longest valid segment starting at (i, j), first move in
            # dirs[d], with at most one clockwise turn allowed.
            f = [[1] * m for _ in range(n)]
            rows = range(n - 1, -1, -1) if dr == 1 else range(n)
            for i in rows:
                ni = i + dr
                if 0 <= ni < n:
                    gi, gni = grid[i], grid[ni]
                    fi, ani, ascw = f[i], f[ni], scw[ni]
                    for j in range(m):
                        jj = j + dc
                        if 0 <= jj < m and gni[jj] == nxt[gi[j]]:
                            a = ani[jj]        # continue straight
                            b = ascw[jj]       # turn clockwise here
                            fi[j] = 1 + (a if a > b else b)
            for i in range(n):
                fi = f[i]
                gi = grid[i]
                for j in range(m):
                    if gi[j] == 1 and fi[j] > ans:
                        ans = fi[j]
        return ans