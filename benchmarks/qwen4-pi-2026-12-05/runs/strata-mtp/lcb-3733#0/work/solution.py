from typing import List

class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        total = n * m
        g = [x for row in grid for x in row]

        # Directions: 0=SE(1,1), 1=SW(1,-1), 2=NW(-1,-1), 3=NE(-1,1)
        # Clockwise 90-degree turn (screen coords, rows grow downward):
        # (dr, dc) -> (dc, -dr), i.e. SE->SW->NW->NE->SE
        DR = (1, 1, -1, -1)
        DC = (1, -1, -1, 1)
        CW = (1, 2, 3, 0)

        # cont[d][c] = length of maximal alternating chain starting at cell c
        # going in direction d. Chain rule: next value is 2 if current is 0 or 1,
        # else 0 (i.e. strict alternation 2,0,2,0... after the first cell).
        cont = [0] * (4 * total)
        for di in range(4):
            dr, dc = DR[di], DC[di]
            off = di * total
            if dr == 1:
                rows = range(n - 1, -1, -1)
            else:
                rows = range(n)
            for i in rows:
                base = i * m
                nb = base + (dr * m + dc)  # index offset of neighbor, may be invalid across edges
                for j in range(m):
                    v = g[base + j]
                    nxt = 0 if v == 2 else 2
                    c = 1
                    ni, nj = i + dr, j + dc
                    if 0 <= ni < n and 0 <= nj < m and g[nb + j] == nxt:
                        c += cont[off + nb + j]
                    cont[off + base + j] = c

        # A[d][c] = length of longest valid straight segment ENDING at cell c
        # moving in direction d, anchored at a cell with value 1
        # (pattern: 1, then 2,0,2,0...).
        A = [0] * (4 * total)
        ans = 0
        for di in range(4):
            dr, dc = DR[di], DC[di]
            off = di * total
            if dr == 1:
                rows = range(n)
            else:
                rows = range(n - 1, -1, -1)
            cwo = CW[di] * total
            for i in rows:
                base = i * m
                pb = base - (dr * m + dc)  # index offset of predecessor cell
                for j in range(m):
                    v = g[base + j]
                    a = 0
                    if v == 1:
                        a = 1
                    else:
                        pi, pj = i - dr, j - dc
                        if 0 <= pi < n and 0 <= pj < m:
                            pa = A[off + pb + j]
                            if pa:
                                pv = g[pb + j]
                                if (pv == 0 and v == 2) or (pv == 2 and v == 0):
                                    a = pa + 1
                                elif pv == 1 and v == 2:
                                    a = 2
                    if a:
                        A[off + base + j] = a
                        if a > ans:
                            ans = a
                        # optional single clockwise turn at this pivot cell
                        t = a + cont[cwo + base + j] - 1
                        if t > ans:
                            ans = t
        return ans