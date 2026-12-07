from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float("-inf")
        # dp[i][j][k]: max profit reaching (i, j) with at most k neutralizations used (k in 0,1,2)
        # Use rolling rows.
        prev = [[NEG] * 3 for _ in range(n)]
        cur = [[NEG] * 3 for _ in range(n)]

        for i in range(m):
            for j in range(n):
                c = coins[i][j]
                if i == 0 and j == 0:
                    # Start cell: neutralizing it (if a robber) yields 0 instead of c.
                    cur[0][0] = c
                    cur[0][1] = max(c, 0)
                    cur[0][2] = max(c, 0)
                    continue

                for k in range(3):
                    # Best profit reaching (i, j) with at most k neutralizations before this cell.
                    best = NEG
                    if i > 0:
                        best = prev[j][k]
                    if j > 0 and cur[j - 1][k] > best:
                        best = cur[j - 1][k]

                    if best == NEG:
                        cur[j][k] = NEG
                        continue

                    # Option 1: do not neutralize this cell -> gain c.
                    val = best + c

                    # Option 2: neutralize this cell (only meaningful for k >= 1) -> gain 0.
                    if k >= 1:
                        best2 = NEG
                        if i > 0:
                            best2 = prev[j][k - 1]
                        if j > 0 and cur[j - 1][k - 1] > best2:
                            best2 = cur[j - 1][k - 1]
                        if best2 != NEG and best2 > val:
                            val = best2

                    cur[j][k] = val

            prev, cur = cur, prev

        return prev[n - 1][2]