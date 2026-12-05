class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        # Think of t = '1' + s + '1'. Its runs of '1's alternate with runs of '0'.
        # A valid trade zeroes an interior run of '1's (surrounded by '0's),
        # which merges its neighboring zero-runs into one block of '0's
        # surrounded by '1's; filling that merged block nets
        # (left zero-run) + (right zero-run) active sections.
        ones = s.count('1')
        # Collect zero-run lengths in t without building it explicitly.
        runs = []
        n = len(s)
        i = 0
        while i < n:
            if s[i] == '0':
                j = i
                while j < n and s[j] == '0':
                    j += 1
                runs.append(j - i)
                i = j
            else:
                i += 1
        # t starts and ends with '1', so every zero-run of s is a gap between
        # two '1'-groups of t: runs = [g_1, ..., g_{k-1}] for k groups.
        # Interior groups are a_2..a_{k-1}; best gain = max adjacent pair sum.
        best = 0
        for i in range(len(runs) - 1):
            if runs[i] + runs[i + 1] > best:
                best = runs[i] + runs[i + 1]
        return ones + best