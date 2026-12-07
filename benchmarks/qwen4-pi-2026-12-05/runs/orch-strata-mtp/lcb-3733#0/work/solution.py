from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        M = m + 2
        size = (n + 2) * M
        # Padded flat grid; border sentinel 3 never matches 2 - v (v in {0,1,2}).
        gf = [3] * size
        for i in range(n):
            base = (i + 1) * M + 1
            gf[base:base + m] = grid[i]

        DIRS = ((1, 1), (1, -1), (-1, -1), (-1, 1))

        # Step 1: S[k] = straight alternating-chain length per direction.
        S = []
        orders = []
        for di, dj in DIRS:
            step = di * M + dj
            rows = range(n, 0, -1) if di == 1 else range(1, n + 1)
            cols = range(m, 0, -1) if dj == 1 else range(1, m + 1)
            order = [i * M + j for i in rows for j in cols]
            orders.append(order)
            s = [0] * size
            for idx in order:
                v = gf[idx]
                if v == 1:
                    continue
                if gf[idx + step] == 2 - v:
                    s[idx] = 1 + s[idx + step]
                else:
                    s[idx] = 1
            S.append(s)

        # Step 2/3: T[k] with at most one clockwise turn; accumulate answer.
        best = 0
        for k in range(4):
            di, dj = DIRS[k]
            step = di * M + dj
            order = orders[k]
            t = [0] * size
            snext = S[(k + 1) & 3]
            for idx in order:
                v = gf[idx]
                if v == 1:
                    if best < 1:
                        best = 1
                    if gf[idx + step] == 2:
                        c = t[idx + step] + 1
                        if c > best:
                            best = c
                    continue
                val = snext[idx]
                if gf[idx + step] == 2 - v:
                    c = t[idx + step] + 1
                    if c > val:
                        val = c
                t[idx] = val
            S[(k + 1) & 3] = None  # free; last user of this S was T[k]
        return best