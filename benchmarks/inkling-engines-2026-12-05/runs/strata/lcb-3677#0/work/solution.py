from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m = len(coins)
        n = len(coins[0])
        NEG = float('-inf')
        prev = [[NEG] * n for _ in range(3)]
        curr = [[NEG] * n for _ in range(3)]
        for i in range(m):
            for j in range(n):
                c = coins[i][j]
                if i == 0 and j == 0:
                    curr[0][0] = c
                    if c < 0:
                        curr[1][0] = 0
                    continue
                for k in range(3):
                    best = NEG
                    if i > 0:
                        best = prev[k][j]
                    if j > 0:
                        v = curr[k][j - 1]
                        if v > best:
                            best = v
                    if best == NEG:
                        continue
                    # option 1: don't neutralize, gain the cell value
                    v = best + c
                    if v > curr[k][j]:
                        curr[k][j] = v
                    # option 2: neutralize a robber (only if robber present and k < 2)
                    if c < 0 and k < 2:
                        nk = k + 1
                        if best > curr[nk][j]:
                            curr[nk][j] = best
            prev, curr = curr, [[NEG] * n for _ in range(3)]
        return max(prev[k][n - 1] for k in range(3))
