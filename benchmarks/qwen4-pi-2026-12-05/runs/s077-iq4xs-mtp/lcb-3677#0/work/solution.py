from typing import List

NEG = float('-inf')


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        # dp[j][k]: max coins at cell (i,j) having neutralized k robbers
        dp = [[NEG] * 3 for _ in range(n)]
        for i in range(m):
            ndp = [[NEG] * 3 for _ in range(n)]
            row = coins[i]
            for j in range(n):
                left = [ndp[j - 1][k] for k in range(3)] if j > 0 else None
                up = dp[j] if i > 0 else None
                if i == 0 and j == 0:
                    c = row[0]
                    ndp[0][0] = c
                    if c < 0:
                        for k in range(1, 3):
                            ndp[0][k] = 0
                    continue
                best = [NEG, NEG, NEG]
                for k in range(3):
                    if up is not None:
                        v = up[k]
                        if v != NEG:
                            best[k] = v
                    if left is not None:
                        v = left[k]
                        if v != NEG and v > best[k]:
                            best[k] = v
                if best[0] == NEG:
                    continue
                c = row[j]
                for k in range(3):
                    v = best[k]
                    if c >= 0:
                        if v + c > ndp[j][k]:
                            ndp[j][k] = v + c
                    else:
                        if v + c > ndp[j][k]:
                            ndp[j][k] = v + c
                        if k > 0 and best[k - 1] != NEG and best[k - 1] > ndp[j][k]:
                            ndp[j][k] = best[k - 1]  # neutralize: gain 0 here
            dp = ndp
        return max(dp[n - 1])