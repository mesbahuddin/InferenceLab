All checks pass. Summary:

**`solution.py`** (in the working folder):

```python
class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        total_ones = s.count('1')
        best_gain = 0
        i = 0
        while i < n:
            if s[i] == '1':
                j = i
                while j < n and s[j] == '1':
                    j += 1
                if i > 0 and j < n:  # run surrounded by '0's in augmented t
                    left = 0
                    k = i - 1
                    while k >= 0 and s[k] == '0':
                        left += 1
                        k -= 1
                    right = 0
                    k = j
                    while k < n and s[k] == '0':
                        right += 1
                        k += 1
                    best_gain = max(best_gain, left + right)
                i = j
            else:
                i += 1
        return total_ones + best_gain
```

**Approach:** In `t = '1' + s + '1'`, the trade deletes an internal maximal run of 1s (one not touching s's ends) and then flips the merged zero region back to 1s. Net gain = (left zeros + right zeros) adjacent to that run, so the answer is `count('1') + max(left_zeros + right_zeros)` over all such runs (0 if no trade is possible).

**Verification:**
- All 4 samples pass.
- Matches an exhaustive brute-force simulator on 5000 random strings plus edge cases.
- O(n) time — 100k-character inputs (including all-alternating worst case) run in ~12ms.