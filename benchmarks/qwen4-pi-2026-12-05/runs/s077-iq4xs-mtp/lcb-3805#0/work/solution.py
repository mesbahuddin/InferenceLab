class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        t = '1' + s + '1'
        n = len(t)
        ones = t.count('1') - 2  # exclude the two augmented '1's

        # Parse t into runs of equal characters
        runs = []  # (char, length)
        i = 0
        while i < n:
            j = i
            while j < n and t[j] == t[i]:
                j += 1
            runs.append((t[i], j - i))
            i = j

        # For each interior block of '1's (not the augmented ends),
        # removing it merges the surrounding zero blocks; net gain = z_left + z_right.
        best = 0
        for k in range(1, len(runs) - 1):
            if runs[k][0] == '1':
                best = max(best, runs[k - 1][1] + runs[k + 1][1])
        return ones + best
