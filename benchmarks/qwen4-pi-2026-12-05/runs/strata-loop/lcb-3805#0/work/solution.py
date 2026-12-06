class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        # Augment with '1' at both ends: t = '1' + s + '1'.
        # A trade removes an interior block of '1's (surrounded by '0's) and
        # fills the merged zero region it joins. The net gain equals the sum
        # of the two zero-gaps adjacent to the removed block. The best such
        # gain is the maximum sum of consecutive zero-gaps in t; filling any
        # other zero run is never better.
        t = '1' + s + '1'
        ones = s.count('1')

        # Collect lengths of zero runs in t. Since t starts and ends with '1',
        # zero runs are exactly the gaps between consecutive '1' blocks.
        gaps = []
        n = len(t)
        i = 0
        while i < n:
            if t[i] == '0':
                j = i
                while j < n and t[j] == '0':
                    j += 1
                gaps.append(j - i)
                i = j
            else:
                i += 1

        # Interior '1' blocks correspond to pairs of consecutive zero-gaps.
        best = 0
        for k in range(len(gaps) - 1):
            best = max(best, gaps[k] + gaps[k + 1])

        return ones + best
