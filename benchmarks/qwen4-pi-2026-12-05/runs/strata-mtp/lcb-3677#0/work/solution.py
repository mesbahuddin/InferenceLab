from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float("-inf")
        # prev[j][k]: best profit reaching previous-row cell (i-1, j)
        # using at most k neutralizations
        prev = [[NEG] * 3 for _ in range(n)]
        # prefix maxima over k for previous row
        for i in range(m):
            pprev = [[NEG] * 3 for _ in range(n)]
            for j in range(n):
                run = NEG
                for k in range(3):
                    if prev[j][k] > run:
                        run = prev[j][k]
                    pprev[j][k] = run
            cur = [[NEG] * 3 for _ in range(n)]
            prev_left = [NEG] * 3  # prefix maxima over k for cell (i, j-1)
            for j in range(n):
                c = coins[i][j]
                cell = [NEG] * 3
                if i == 0 and j == 0:
                    cell[0] = c
                    if c < 0:
                        cell[1] = 0
                else:
                    up = pprev[j]
                    for k in range(3):
                        best = up[k]
                        if prev_left[k] > best:
                            best = prev_left[k]
                        if best != NEG:
                            cell[k] = best + c
                            if c < 0 and k >= 1:
                                no_neutral = up[k - 1] if up[k - 1] > prev_left[k - 1] else prev_left[k - 1]
                                if no_neutral > cell[k]:
                                    cell[k] = no_neutral
                cur[j] = cell
                run = NEG
                for k in range(3):
                    if cell[k] > run:
                        run = cell[k]
                    prev_left[k] = run
            prev = cur
        return max(prev[n - 1])