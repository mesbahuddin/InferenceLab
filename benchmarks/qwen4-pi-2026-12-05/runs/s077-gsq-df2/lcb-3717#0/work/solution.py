from typing import List

class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        OFFSET = 10**6
        SIZE = 2 * OFFSET + 1  # Fenwick tree size (values -10^6..10^6 -> positions 1..SIZE)
        
        # Fenwick trees for count and sum
        cnt_tree = [0] * (SIZE + 1)
        sum_tree = [0] * (SIZE + 1)
        
        # Inline Fenwick update
        def update(val, dc, ds):
            i = val + OFFSET + 1
            while i <= SIZE:
                cnt_tree[i] += dc
                sum_tree[i] += ds
                i += i & (-i)
        
        # Inline Fenwick prefix query for count
        def query_cnt(i):
            s = 0
            while i > 0:
                s += cnt_tree[i]
                i -= i & (-i)
            return s
        
        # Inline Fenwick prefix query for sum
        def query_sum(i):
            s = 0
            while i > 0:
                s += sum_tree[i]
                i -= i & (-i)
            return s
        
        # Find kth smallest value using binary lifting on cnt_tree
        LOG = SIZE.bit_length()
        def find_kth(kth):
            pos = 0
            rem = kth
            for i in range(LOG - 1, -1, -1):
                bit = 1 << i
                nxt = pos + bit
                if nxt <= SIZE and cnt_tree[nxt] < rem:
                    rem -= cnt_tree[nxt]
                    pos = nxt
            # pos+1 is the Fenwick position of the kth smallest element
            # value = position - 1 - OFFSET
            return pos - OFFSET
        
        # Compute cost for each window of size x
        num_windows = n - x + 1
        costs = [0] * num_windows
        total_sum = 0
        m = x // 2  # 0-indexed position of "median" in sorted window
        kth = m + 1  # 1-indexed position to find
        
        # Initialize with first x elements
        for i in range(x):
            val = nums[i]
            update(val, 1, val)
            total_sum += val
        
        # Compute cost for first window
        med = find_kth(kth)
        pos_med = med + OFFSET + 1
        cnt_below = query_cnt(pos_med - 1)
        sum_below = query_sum(pos_med - 1)
        cnt_at = query_cnt(pos_med) - cnt_below
        cnt_above = x - cnt_below - cnt_at
        sum_above = total_sum - sum_below - med * cnt_at
        costs[0] = (med * cnt_below - sum_below) + (sum_above - med * cnt_above)
        
        # Slide window
        for i in range(x, n):
            out_val = nums[i - x]
            update(out_val, -1, -out_val)
            total_sum -= out_val
            
            in_val = nums[i]
            update(in_val, 1, in_val)
            total_sum += in_val
            
            med = find_kth(kth)
            pos_med = med + OFFSET + 1
            cnt_below = query_cnt(pos_med - 1)
            sum_below = query_sum(pos_med - 1)
            cnt_at = query_cnt(pos_med) - cnt_below
            cnt_above = x - cnt_below - cnt_at
            sum_above = total_sum - sum_below - med * cnt_at
            costs[i - x + 1] = (med * cnt_below - sum_below) + (sum_above - med * cnt_above)
        
        # DP: select k non-overlapping windows with minimum total cost
        # dp[j][i] = min cost using j non-overlapping windows from first i elements
        INF = float('inf')
        dp = [[INF] * (n + 1) for _ in range(k + 1)]
        for i in range(n + 1):
            dp[0][i] = 0
        
        for j in range(1, k + 1):
            for i in range(j * x, n + 1):
                # Option 1: don't place a window ending at position i-1
                dp[j][i] = dp[j][i - 1]
                # Option 2: place a window at [i-x, i-1]
                val = dp[j - 1][i - x] + costs[i - x]
                if val < dp[j][i]:
                    dp[j][i] = val
        
        return dp[k][n]