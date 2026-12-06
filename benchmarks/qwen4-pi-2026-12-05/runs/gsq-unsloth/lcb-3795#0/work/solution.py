from typing import List

class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        
        # If all elements are already zero, no queries needed
        if all(x == 0 for x in nums):
            return 0
        
        max_val = max(nums)
        mask = (1 << (max_val + 1)) - 1
        
        # dp[i] is a bitset: bit s is set if sum s is achievable for index i
        # using a subset of the vals from queries covering i processed so far.
        dp = [1] * n  # bit 0 is always set (empty subset sums to 0)
        
        for k, (l, r, val) in enumerate(queries):
            # For each index in [l, r], update achievable sums with this query's val
            for i in range(l, r + 1):
                dp[i] = (dp[i] | (dp[i] << val)) & mask
            
            # Check if all indices can reach exactly zero
            if all((dp[i] >> nums[i]) & 1 for i in range(n)):
                return k + 1
        
        return -1