class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        total = s.count('1')
        best = 0
        runs = []  # (char, length) of maximal runs
        i = 0
        while i < n:
            j = i
            while j < n and s[j] == s[i]:
                j += 1
            runs.append((s[i], j - i))
            i = j
        # With t = '1' + s + '1', a valid trade deletes an internal '1'-run
        # (not touching either end) and fills the merged zero region between
        # its neighboring zero-runs. Gain = left zero run + right zero run.
        for idx in range(1, len(runs) - 1):
            if runs[idx][0] == '1':
                gain = runs[idx - 1][1] + runs[idx + 1][1]
                if gain > best:
                    best = gain
        return total + best