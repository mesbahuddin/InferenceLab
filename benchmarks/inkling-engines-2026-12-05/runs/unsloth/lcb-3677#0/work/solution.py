from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m = len(coins)
        n = len(coins[0])
        NEG = -10**18

        # prev[k][j] = best coins reaching cell (i-1, j) with k neutralizations used
        prev = [[NEG] * n for _ in range(3)]
        ans = NEG

        for i in range(m):
            new_prev = [[NEG] * n for _ in range(3)]
            left = [NEG, NEG, NEG]
            row = coins[i]
            for j in range(n):
                val = row[j]
                best0 = prev[0][j] if prev[0][j] > left[0] else left[0]
                best1 = prev[1][j] if prev[1][j] > left[1] else left[1]
                best2 = prev[2][j] if prev[2][j] > left[2] else left[2]

                cell = [NEG, NEG, NEG]
                if i == 0 and j == 0:
                    # starting cell, nothing before it
                    cell[0] = val
                    if val < 0:
                        cell[1] = 0
                else:
                    if best0 != NEG:
                        cell[0] = best0 + val
                        if val < 0:
                            cell[1] = best0  # neutralize -> gain 0, k=1
                    if best1 != NEG:
                        c1 = best1 + val
                        if c1 > cell[1]:
                            cell[1] = c1
                        if val < 0:
                            if best1 > cell[2]:
                                cell[2] = best1  # neutralize -> gain 0, k=2
                    if best2 != NEG:
                        c2 = best2 + val
                        if c2 > cell[2]:
                            cell[2] = c2

                new_prev[0][j] = cell[0]
                new_prev[1][j] = cell[1]
                new_prev[2][j] = cell[2]
                left = cell
                if i == m - 1 and j == n - 1:
                    ans = cell[0]
                    if cell[1] > ans:
                        ans = cell[1]
                    if cell[2] > ans:
                        ans = cell[2]

            prev = new_prev

        return ans
