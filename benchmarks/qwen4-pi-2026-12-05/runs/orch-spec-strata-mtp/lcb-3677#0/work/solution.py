from typing import List

NEG = float('-inf')


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        # dp[j][k] = max profit at current row, column j, having neutralized
        # AT MOST k robbers so far (k in 0..2). dp[j][k] >= dp[j][k-1].
        c00 = coins[0][0]
        prev = [[NEG] * 3 for _ in range(n)]
        if c00 >= 0:
            prev[0][0] = prev[0][1] = prev[0][2] = c00
        else:
            prev[0][0] = c00
            prev[0][1] = 0
            prev[0][2] = 0
        # rest of row 0 (moves right only)
        for j in range(1, n):
            c = coins[0][j]
            pj = prev[j - 1]
            if c >= 0:
                for k in range(3):
                    prev[j][k] = pj[k] + c
            else:
                for k in range(3):
                    val = pj[k] + c  # pay the robbery
                    if k > 0 and pj[k - 1] > val:
                        val = pj[k - 1]
                    prev[j][k] = val

        for i in range(1, m):
            cur = [[NEG] * 3 for _ in range(n)]
            # first column: only from above
            c = coins[i][0]
            p0 = prev[0]
            if c >= 0:
                for k in range(3):
                    cur[0][k] = p0[k] + c
            else:
                for k in range(3):
                    val = p0[k] + c  # pay the robbery
                    if k > 0 and p0[k - 1] > val:
                        val = p0[k - 1]
                    cur[0][k] = val
            # rest of row
            for j in range(1, n):
                c = coins[i][j]
                cj = cur[j - 1]
                pj = prev[j]
                if c >= 0:
                    for k in range(3):
                        best = pj[k] if pj[k] > cj[k] else cj[k]
                        cur[j][k] = best + c
                else:
                    for k in range(3):
                        best = pj[k] if pj[k] > cj[k] else cj[k]
                        val = best + c  # pay the robbery
                        if k > 0:
                            alt = pj[k - 1] if pj[k - 1] > cj[k - 1] else cj[k - 1]
                            if alt > val:
                                val = alt
                        cur[j][k] = val
            prev = cur

        end = prev[n - 1]
        return end[2]