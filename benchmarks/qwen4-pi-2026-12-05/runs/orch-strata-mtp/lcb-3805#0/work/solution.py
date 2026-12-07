class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        ones = s.count('1')
        zeros = []  # lengths of consecutive '0' runs, in order
        i, n = 0, len(s)
        while i < n:
            j = i
            while j < n and s[j] == s[i]:
                j += 1
            if s[i] == '0':
                zeros.append(j - i)
            i = j
        best = 0
        for k in range(len(zeros) - 1):
            best = max(best, zeros[k] + zeros[k + 1])
        return ones + best
