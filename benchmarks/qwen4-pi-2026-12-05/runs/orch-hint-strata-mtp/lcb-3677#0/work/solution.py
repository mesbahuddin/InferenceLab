from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float("-inf")
        # dp[k][j]: best profit to reach current cell with k neutralizations used
        # rows iterated; we keep 3 layers over columns
        prev0 = [NEG] * n
        prev1 = [NEG] * n
        prev2 = [NEG] * n
        # sentinel handling: cells unreachable except start
        for i in range(m):
            cur0 = [NEG] * n
            cur1 = [NEG] * n
            cur2 = [NEG] * n
            row = coins[i]
            for j in range(n):
                v = row[j]
                if i == 0 and j == 0:
                    c0 = v
                    c1 = v if v > 0 else 0  # neutralize first cell if robber
                    c2 = c1
                else:
                    # best value arriving at (i, j) with k used, from up/left with 0..k used
                    best0 = cur0[j - 1] if j > 0 else NEG
                    best1 = cur1[j - 1] if j > 0 else NEG
                    best2 = cur2[j - 1] if j > 0 else NEG
                    up0, up1, up2 = prev0[j], prev1[j], prev2[j]
                    if up0 > best0:
                        best0 = up0
                    if up1 > best1:
                        best1 = up1
                    if up2 > best2:
                        best2 = up2
                    if v >= 0:
                        c0 = best0 + v
                        c1 = (best1 if best1 > best0 else best0) + v
                        c2 = (best2 if best2 > best1 else best1) + v
                    else:
                        # options: pay (+v, keeps charge count) or neutralize here
                        # (cell value 0, consumes one charge from prior state)
                        c0 = best0 + v
                        c1 = best0 if best0 > best1 + v else best1 + v
                        c2 = best1 if best1 > best2 + v else best2 + v
                cur0[j] = c0
                cur1[j] = c1
                cur2[j] = c2
            prev0, prev1, prev2 = cur0, cur1, cur2
        return max(prev0[n - 1], prev1[n - 1], prev2[n - 1])