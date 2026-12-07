from typing import List

class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])

        # Flatten grid for faster access
        g = [0] * (n * m)
        for i in range(n):
            row = grid[i]
            base = i * m
            for j in range(m):
                g[base + j] = row[j]

        # Diagonal directions: 0=NE(-1,1), 1=SE(1,1), 2=SW(1,-1), 3=NW(-1,-1)
        # Clockwise turn: NE->SE->SW->NW->NE, i.e. cw[d] = (d+1) % 4
        dr = (-1, 1, 1, -1)
        dc = (1, 1, -1, -1)

        size = n * m
        # f_true[d*size + idx]: max cells addable AFTER cell idx, arrived via dir d, already turned (only continue allowed)
        # f_false[d*size + idx]: same but not yet turned (continue or turn allowed)
        f_true = [0] * (4 * size)
        f_false = [0] * (4 * size)

        # Precompute expected next value per cell: 0 if current==2 else 2
        # expected(v): v==2 -> 0 ; v==1 -> 2 ; v==0 -> 2
        expected = [0] * size
        for idx in range(size):
            expected[idx] = 0 if g[idx] == 2 else 2

        # Step 1: f_true for each direction (t=True -> only continue, no turn)
        for d in range(4):
            rd = dr[d]
            cd = dc[d]
            base = d * size
            if d == 0:      # NE (-1,1): need (r-1,c+1) first -> r asc, c desc
                rs = range(n); cs = range(m - 1, -1, -1)
            elif d == 1:    # SE (1,1): need (r+1,c+1) first -> r desc, c desc
                rs = range(n - 1, -1, -1); cs = range(m - 1, -1, -1)
            elif d == 2:    # SW (1,-1): need (r+1,c-1) first -> r desc, c asc
                rs = range(n - 1, -1, -1); cs = range(m)
            else:           # NW (-1,-1): need (r-1,c-1) first -> r asc, c asc
                rs = range(n); cs = range(m)
            for r in rs:
                rbase = r * m
                for c in cs:
                    idx = rbase + c
                    nr = r + rd
                    nc = c + cd
                    best = 0
                    if 0 <= nr < n and 0 <= nc < m:
                        nidx = nr * m + nc
                        if g[nidx] == expected[idx]:
                            best = 1 + f_true[base + nidx]
                    f_true[base + idx] = best

        # Step 2: f_false for each direction (can continue or turn once)
        for d in range(4):
            rd = dr[d]
            cd = dc[d]
            dcw = (d + 1) & 3
            rc = dr[dcw]
            cc = dc[dcw]
            base = d * size
            base_cw = dcw * size
            if d == 0:
                rs = range(n); cs = range(m - 1, -1, -1)
            elif d == 1:
                rs = range(n - 1, -1, -1); cs = range(m - 1, -1, -1)
            elif d == 2:
                rs = range(n - 1, -1, -1); cs = range(m)
            else:
                rs = range(n); cs = range(m)
            for r in rs:
                rbase = r * m
                for c in cs:
                    idx = rbase + c
                    ev = expected[idx]
                    best = 0
                    # continue in direction d
                    nr = r + rd
                    nc = c + cd
                    if 0 <= nr < n and 0 <= nc < m:
                        nidx = nr * m + nc
                        if g[nidx] == ev:
                            val = 1 + f_false[base + nidx]
                            if val > best:
                                best = val
                    # turn to clockwise direction (t becomes True)
                    nr2 = r + rc
                    nc2 = c + cc
                    if 0 <= nr2 < n and 0 <= nc2 < m:
                        nidx2 = nr2 * m + nc2
                        if g[nidx2] == ev:
                            val = 1 + f_true[base_cw + nidx2]
                            if val > best:
                                best = val
                    f_false[base + idx] = best

        # Step 3: answer = max over starting cells (value 1)
        # segment = start(1) + next(2) + continuation
        ans = 0
        for r in range(n):
            rbase = r * m
            for c in range(m):
                idx = rbase + c
                if g[idx] == 1:
                    if ans < 1:
                        ans = 1
                    for d in range(4):
                        nr = r + dr[d]
                        nc = c + dc[d]
                        if 0 <= nr < n and 0 <= nc < m:
                            nidx = nr * m + nc
                            if g[nidx] == 2:
                                val = 2 + f_false[d * size + nidx]
                                if val > ans:
                                    ans = val
        return ans