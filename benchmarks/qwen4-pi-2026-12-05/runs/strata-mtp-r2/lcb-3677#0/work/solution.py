from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float('-inf')
        # dp[j][k] for current row: max coins reaching cell with k neutralizations used
        dp = [[NEG] * 3 for _ in range(n)]
        for i in range(m):
            new_dp = [[NEG] * 3 for _ in range(n)]
            for j in range(n):
                c = coins[i][j]
                if i == 0 and j == 0:
                    new_dp[0][0] = c
                    if c < 0:
                        new_dp[0][1] = 0
                        new_dp[0][2] = 0
                    continue
                best = [NEG, NEG, NEG]
                # from up
                if i > 0:
                    for k in range(3):
                        if dp[j][k] > best[k]:
                            best[k] = dp[j][k]
                # from left
                if j > 0:
                    for k in range(3):
                        if new_dp[j-1][k] > best[k]:
                            best[k] = new_dp[j-1][k]
                for k in range(3):
                    if best[k] == NEG:
                        continue
                    # not robbed / no robbery here
                    if c >= 0:
                        if best[k] + c > new_dp[j][k]:
                            new_dp[j][k] = best[k] + c
                    else:
                        # take coins as-is
                        if best[k] + c > new_dp[j][k]:
                            new_dp[j][k] = best[k] + c
                        # neutralize
                        if k + 1 < 3 and best[k] > new_dp[j][k+1]:
                            new_dp[j][k+1] = best[k]
            dp = new_dp
        return max(dp[n-1])