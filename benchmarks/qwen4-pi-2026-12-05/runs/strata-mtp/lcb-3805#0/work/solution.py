class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        t = '1' + s + '1'
        ones = s.count('1')

        # Collect run lengths of t; runs alternate between '1' and '0'.
        # First and last runs touch the augmented ends, so only runs with
        # index in [1, len-2] are "internal" (surrounded on both sides).
        runs = []
        i, n = 0, len(t)
        while i < n:
            j = i
            while j < n and t[j] == t[i]:
                j += 1
            runs.append((t[i], j - i))
            i = j

        # A valid trade removes one internal 1-run (losing its length) and
        # fills one internal 0-run (gaining its length). Removing an internal
        # 1-run between zero-runs of lengths a and b merges them, so filling
        # the merged run gains a + m + b while losing m -> net gain a + b.
        # This always dominates removing elsewhere and filling the largest
        # single 0-run, so take the best such merge; 0 if no trade is possible.
        best = 0
        for k in range(1, len(runs) - 1):
            if runs[k][0] == '1':
                gain = runs[k - 1][1] + runs[k + 1][1]
                if gain > best:
                    best = gain

        return ones + best