from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG_INF = float('-inf')
        
        # dp[j][k] = max profit to reach current row, column j, with k neutralizations used
        # k can be 0, 1, or 2
        # Use rolling array: only need previous row and current row
        
        # Initialize row 0
        prev = [[NEG_INF] * 3 for _ in range(n)]
        
        # Base case for (0, 0)
        for k in range(3):
            if coins[0][0] >= 0:
                prev[0][k] = coins[0][0]
            else:
                prev[0][k] = coins[0][0] if k == 0 else 0
        
        # Fill rest of row 0 (can only come from left)
        for j in range(1, n):
            for k in range(3):
                if coins[0][j] >= 0:
                    prev[j][k] = prev[j-1][k] + coins[0][j]
                else:
                    # Don't neutralize
                    prev[j][k] = prev[j-1][k] + coins[0][j]
                    # Neutralize (use one more than k-1 from left)
                    if k >= 1:
                        prev[j][k] = max(prev[j][k], prev[j-1][k-1])
        
        # Process rows 1 to m-1
        for i in range(1, m):
            curr = [[NEG_INF] * 3 for _ in range(n)]
            for j in range(n):
                for k in range(3):
                    # Best from above (prev[j][k]) and left (curr[j-1][k])
                    best = NEG_INF
                    if prev[j][k] > best:
                        best = prev[j][k]
                    if j > 0 and curr[j-1][k] > best:
                        best = curr[j-1][k]
                    
                    if best == NEG_INF:
                        continue
                    
                    if coins[i][j] >= 0:
                        curr[j][k] = best + coins[i][j]
                    else:
                        # Don't neutralize
                        curr[j][k] = best + coins[i][j]
                        # Neutralize (use k-1 from prev)
                        if k >= 1:
                            best_neutral = NEG_INF
                            if prev[j][k-1] > best_neutral:
                                best_neutral = prev[j][k-1]
                            if j > 0 and curr[j-1][k-1] > best_neutral:
                                best_neutral = curr[j-1][k-1]
                            if best_neutral > NEG_INF:
                                curr[j][k] = max(curr[j][k], best_neutral)
            prev = curr
        
        return max(prev[n-1])