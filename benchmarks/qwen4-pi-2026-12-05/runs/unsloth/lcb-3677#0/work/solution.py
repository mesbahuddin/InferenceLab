from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float('-inf')

        # dp[j][k] = max coins reaching cell (i, j) with exactly k robbers
        # neutralized so far.
        # In-place row DP: while processing cell (i, j), dp[j] still holds the
        # previous row's values ("from above"), while dp[j-1] already holds the
        # current row's values ("from left").
        dp = [[NEG] * 3 for _ in range(n)]
        v = coins[0][0]
        dp[0][0] = v
        if v < 0:
            dp[0][1] = 0  # neutralize the robber at the start cell

        for i in range(m):
            for j in range(n):
                if i == 0 and j == 0:
                    continue
                val = coins[i][j]
                # Snapshot old "above" values before overwriting dp[j].
                top0 = dp[j][0]
                top1 = dp[j][1]
                top2 = dp[j][2]
                if j > 0:
                    left0 = dp[j - 1][0]
                    left1 = dp[j - 1][1]
                    left2 = dp[j - 1][2]
                else:
                    left0 = left1 = left2 = NEG

                if val >= 0:
                    b0 = NEG
                    if top0 != NEG:
                        b0 = top0 + val
                    if left0 != NEG and left0 + val > b0:
                        b0 = left0 + val
                    b1 = NEG
                    if top1 != NEG:
                        b1 = top1 + val
                    if left1 != NEG and left1 + val > b1:
                        b1 = left1 + val
                    b2 = NEG
                    if top2 != NEG:
                        b2 = top2 + val
                    if left2 != NEG and left2 + val > b2:
                        b2 = left2 + val
                else:
                    b0 = NEG
                    if top0 != NEG and top0 + val > b0:
                        b0 = top0 + val
                    if left0 != NEG and left0 + val > b0:
                        b0 = left0 + val
                    b1 = NEG
                    if top1 != NEG and top1 + val > b1:
                        b1 = top1 + val
                    if top0 > b1:  # neutralize robber at (i, j)
                        b1 = top0
                    if left1 != NEG and left1 + val > b1:
                        b1 = left1 + val
                    if left0 > b1:
                        b1 = left0
                    b2 = NEG
                    if top2 != NEG and top2 + val > b2:
                        b2 = top2 + val
                    if top1 > b2:  # neutralize robber at (i, j)
                        b2 = top1
                    if left2 != NEG and left2 + val > b2:
                        b2 = left2 + val
                    if left1 > b2:
                        b2 = left1

                dp[j][0] = b0
                dp[j][1] = b1
                dp[j][2] = b2
        return max(dp[n - 1])