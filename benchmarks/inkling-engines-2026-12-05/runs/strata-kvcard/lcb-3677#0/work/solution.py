from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m = len(coins)
        n = len(coins[0])
        NEUTRAL = 2
        NEG = float('-inf')

        # prev_row[j][k] = best total coins reaching (i-1, j) using at most k neutralizations
        v0 = coins[0][0]
        if v0 >= 0:
            init = [v0, v0, v0]
        else:
            init = [v0, 0, 0]

        prev_row = []
        for j in range(n):
            v = coins[0][j]
            arr = [NEG] * (NEUTRAL + 1)
            if j == 0:
                arr = list(init)
            else:
                for k in range(NEUTRAL + 1):
                    base = prev_row[j - 1][k]
                    if base == NEG:
                        continue
                    if v >= 0:
                        arr[k] = base + v
                    else:
                        arr[k] = base + v  # take the hit
                        if k >= 1:
                            bp = prev_row[j - 1][k - 1]
                            if bp > arr[k]:
                                arr[k] = bp  # neutralize this robber
            prev_row.append(arr)

        for i in range(1, m):
            curr_row = []
            for j in range(n):
                v = coins[i][j]
                arr = [NEG] * (NEUTRAL + 1)
                for k in range(NEUTRAL + 1):
                    base_up = prev_row[j][k]
                    base_left = curr_row[j - 1][k] if j > 0 else NEG
                    base = base_up if base_up > base_left else base_left
                    if base == NEG:
                        continue
                    if v >= 0:
                        arr[k] = base + v
                    else:
                        arr[k] = base + v  # take the hit
                        if k >= 1:
                            bp_up = prev_row[j][k - 1]
                            bp_left = curr_row[j - 1][k - 1] if j > 0 else NEG
                            bp = bp_up if bp_up > bp_left else bp_left
                            if bp > arr[k]:
                                arr[k] = bp  # neutralize this robber
                curr_row.append(arr)
            prev_row = curr_row

        return int(max(prev_row[n - 1]))
