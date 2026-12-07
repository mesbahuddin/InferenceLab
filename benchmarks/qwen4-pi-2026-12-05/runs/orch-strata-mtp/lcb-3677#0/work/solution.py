from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        NEG = float('-inf')
        m = len(coins)
        n = len(coins[0])
        # Rolling 1D DP arrays per number of neutralizations used (k = 0..2).
        # dpK[j] = max profit reaching (i, j) having used exactly K neutralizations.
        # dp is monotone in k, so the answer is dp2 at (m-1, n-1).
        dp0 = [NEG] * n
        dp1 = [NEG] * n
        dp2 = [NEG] * n
        for i in range(m):
            row = coins[i]
            n0 = [NEG] * n
            n1 = [NEG] * n
            n2 = [NEG] * n
            if i == 0:
                # top predecessor doesn't exist; only left (and the origin)
                v = row[0]
                if v >= 0:
                    n0[0] = v
                    n1[0] = v
                    n2[0] = v
                else:
                    n0[0] = v
                    n1[0] = 0  # neutralize the robber at (0,0)
                    n2[0] = 0
                for j in range(1, n):
                    v = row[j]
                    b0 = n0[j - 1]
                    b1 = n1[j - 1]
                    b2 = n2[j - 1]
                    if v < 0:
                        n0[j] = b0 + v
                        n1[j] = b0 if b0 > b1 + v else b1 + v
                        n2[j] = b1 if b1 > b2 + v else b2 + v
                    else:
                        n0[j] = b0 + v
                        n1[j] = b1 + v
                        n2[j] = b2 + v
            else:
                for j in range(n):
                    v = row[j]
                    # best_prev[k] = max(from top, from left)
                    b0 = dp0[j]
                    b1 = dp1[j]
                    b2 = dp2[j]
                    if j:
                        l0 = n0[j - 1]
                        if l0 > b0:
                            b0 = l0
                        l1 = n1[j - 1]
                        if l1 > b1:
                            b1 = l1
                        l2 = n2[j - 1]
                        if l2 > b2:
                            b2 = l2
                    if v < 0:
                        n0[j] = b0 + v
                        n1[j] = b0 if b0 > b1 + v else b1 + v
                        n2[j] = b1 if b1 > b2 + v else b2 + v
                    else:
                        n0[j] = b0 + v
                        n1[j] = b1 + v
                        n2[j] = b2 + v
            dp0, dp1, dp2 = n0, n1, n2
        return dp2[n - 1]