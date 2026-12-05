from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        q = len(queries)
        MAXV = 10  # val_i <= 10 per constraints

        def feasible(k: int) -> bool:
            # Build difference arrays per val value over the first k queries,
            # then prefix-sum to get, for each index, how many covering
            # queries have each val in [1, MAXV].
            diff = [[0] * (n + 1) for _ in range(MAXV + 1)]
            for j in range(k):
                l, r, val = queries[j]
                diff[val][l] += 1
                diff[val][r + 1] -= 1

            # counts[v][i] = number of queries (among first k) with this val
            # that cover index i.
            counts = [[0] * (MAXV + 1) for _ in range(n)]
            for v in range(1, MAXV + 1):
                row = diff[v]
                running = 0
                for i in range(n):
                    running += row[i]
                    counts[i][v] = running

            # For each index, check bounded subset-sum == nums[i].
            for i in range(n):
                T = nums[i]
                if T == 0:
                    continue
                ci = counts[i]
                # Quick check: total available value must be >= T.
                total = 0
                for v in range(1, MAXV + 1):
                    if ci[v]:
                        total += v * ci[v]
                        if total >= T:
                            break
                if total < T:
                    return False

                # Bitset subset-sum (bounded knapsack via binary splitting).
                dp = 1  # bit s set => sum s achievable
                mask = (1 << (T + 1)) - 1
                for v in range(1, MAXV + 1):
                    c = ci[v]
                    if c == 0:
                        continue
                    # Binary splitting of the bounded count c.
                    chunk = 1
                    rem = c
                    while rem > 0:
                        t = chunk if chunk < rem else rem
                        dp |= dp << (v * t)
                        dp &= mask
                        rem -= t
                        chunk <<= 1
                if not ((dp >> T) & 1):
                    return False
            return True

        # If even all queries can't zero the array, impossible.
        if not feasible(q):
            return -1

        # Binary search for the minimum feasible k.
        lo, hi = 0, q
        while lo < hi:
            mid = (lo + hi) // 2
            if feasible(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo