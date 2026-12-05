from typing import List


class Solution:
    def lenOfVDiagonal(self, grid: List[List[int]]) -> int:
        n = len(grid)
        m = len(grid[0])
        g = [x for row in grid for x in row]

        # Diagonal directions ordered so that clockwise turn = index + 1 (mod 4):
        # SE(1,1) -> SW(1,-1) -> NW(-1,-1) -> NE(-1,1) -> SE ...
        dr = (1, 1, -1, -1)
        dc = (1, -1, -1, 1)

        # State encoding: ((r*m + c) << 3) | (d << 1) | t
        #   d: current diagonal direction, t: already turned (0/1)
        # memo[s] = length of longest valid segment starting at this state
        # (counting the cell itself), 0 means "not computed yet".
        memo = [0] * (n * m * 8)

        stack = []
        roots = []
        for idx in range(n * m):
            if g[idx] == 1:
                for d in range(4):
                    s = (idx << 3) | (d << 1)
                    roots.append(s)
                    stack.append(s)

        while stack:
            s = stack.pop()
            if s < 0:
                # Post-visit: all children already memoized; compute this state.
                s = ~s
                idx = s >> 3
                d = (s >> 1) & 3
                t = s & 1
                r, c = divmod(idx, m)
                exp = 0 if g[idx] == 2 else 2  # value expected at the next cell
                res = 1

                # Continue straight (turn state unchanged).
                nr = r + dr[d]
                nc = c + dc[d]
                if 0 <= nr < n and 0 <= nc < m:
                    cs = (((nr * m + nc) << 3) | (d << 1) | t)
                    if g[nr * m + nc] == exp:
                        v = memo[cs] + 1
                        if v > res:
                            res = v

                # Make one clockwise 90-degree turn (only if not already turned).
                if not t:
                    d2 = (d + 1) & 3
                    nr = r + dr[d2]
                    nc = c + dc[d2]
                    if 0 <= nr < n and 0 <= nc < m:
                        cs = ((nr * m + nc) << 3) | (d2 << 1) | 1
                        if g[nr * m + nc] == exp:
                            v = memo[cs] + 1
                            if v > res:
                                res = v

                memo[s] = res
                continue

            if memo[s]:
                continue

            idx = s >> 3
            d = (s >> 1) & 3
            t = s & 1
            r, c = divmod(idx, m)
            exp = 0 if g[idx] == 2 else 2

            # Mark for post-processing, then push valid children first.
            stack.append(~s)

            nr = r + dr[d]
            nc = c + dc[d]
            if 0 <= nr < n and 0 <= nc < m:
                cs = (((nr * m + nc) << 3) | (d << 1) | t)
                if g[nr * m + nc] == exp and not memo[cs]:
                    stack.append(cs)

            if not t:
                d2 = (d + 1) & 3
                nr = r + dr[d2]
                nc = c + dc[d2]
                if 0 <= nr < n and 0 <= nc < m:
                    cs = ((nr * m + nc) << 3) | (d2 << 1) | 1
                    if g[nr * m + nc] == exp and not memo[cs]:
                        stack.append(cs)

        ans = 0
        for s in roots:
            v = memo[s]
            if v > ans:
                ans = v
        return ans